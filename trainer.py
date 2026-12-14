import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import ReduceLROnPlateau
from models import build_mobilenet_model, BasicCNN
from data_loader import create_data_loaders
import os
import sys
from pathlib import Path
from tqdm import tqdm
import json

# Configuration
DATASET_ROOT = "MobileNet_Live_Dataset/dataset"
MODELS_DIR = "models"
BATCH_SIZE = 16
EPOCHS = 50
LR = 0.0005
VALIDATION_SPLIT = 0.2

def ensure_models_dir():
    """Create models directory if it doesn't exist."""
    os.makedirs(MODELS_DIR, exist_ok=True)

def train_model(model_type='face', arch='mobilenet'):
    """
    Train a MobileNet model on the dataset.
    
    Args:
        model_type: 'face' or 'iris'
        arch: 'mobilenet' or 'cnn'
    """
    ensure_models_dir()
    
    data_path = os.path.join(DATASET_ROOT, model_type)
    save_path = os.path.join(MODELS_DIR, f"{model_type}_{arch}_model.pth")
    classes_path = os.path.join(MODELS_DIR, f"{model_type}_classes.json")
    metadata_path = os.path.join(MODELS_DIR, f"{model_type}_{arch}_metadata.json")

    print("\n" + "="*60)
    print(f"=== Training {model_type.upper()} Model with MobileNetV2 ===")
    print("="*60)
    print(f"Dataset Path: {data_path}")
    
    # Check dataset exists
    if not os.path.exists(data_path):
        print(f"ERROR: Dataset folder '{data_path}' not found.")
        print("Run dataset.py first to collect data.")
        return False

    # Get classes
    classes = [d for d in os.listdir(data_path) if os.path.isdir(os.path.join(data_path, d))]
    
    if len(classes) < 1:
        print(f"ERROR: Found no classes in '{data_path}'")
        return False
    
    if len(classes) < 2:
        print(f"WARNING: Found only {len(classes)} class(es). Typically need at least 2 for meaningful classification.")

    print(f"Found {len(classes)} classes: {classes}")

    # Load Data
    try:
        print("\nLoading dataset...")
        train_loader, val_loader, class_names = create_data_loaders(
            data_path, 
            batch_size=BATCH_SIZE,
            validation_split=VALIDATION_SPLIT
        )
        print(f"Train batches: {len(train_loader)}, Val batches: {len(val_loader)}")
    except Exception as e:
        print(f"ERROR loading data: {e}")
        return False

    # Setup Device
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f"Training on: {device}")
    if device.type == 'cuda':
        print(f"GPU: {torch.cuda.get_device_name(0)}")

    # Build Model
    if arch == 'mobilenet':
        print("\nBuilding MobileNetV2 model...")
        model = build_mobilenet_model(num_classes=len(class_names), pretrained=True)
    else:
        print("\nBuilding Basic CNN model...")
        model = BasicCNN(num_classes=len(class_names))
        
    model = model.to(device)
    
    # Count trainable parameters
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Total parameters: {total_params:,}")
    print(f"Trainable parameters: {trainable_params:,}")

    # Loss and Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()), 
        lr=LR,
        weight_decay=1e-5
    )
    scheduler = ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=3)

    # Training Loop
    print("\n" + "="*60)
    print("Starting Training...")
    print("="*60)
    
    best_val_loss = float('inf')
    best_model_state = None
    patience_counter = 0
    patience = 5

    for epoch in range(EPOCHS):
        # Train Phase
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        print(f"\nEpoch {epoch+1}/{EPOCHS}")
        
        with tqdm(train_loader, desc="Training", unit="batch") as progress_bar:
            for inputs, labels in progress_bar:
                inputs, labels = inputs.to(device), labels.to(device)
                
                optimizer.zero_grad()
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                train_total += labels.size(0)
                train_correct += (predicted == labels).sum().item()
                
                progress_bar.set_postfix({
                    'loss': f'{train_loss/train_total:.4f}',
                    'acc': f'{100*train_correct/train_total:.2f}%'
                })

        train_loss /= len(train_loader)
        train_acc = 100 * train_correct / train_total

        # Validation Phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad(), tqdm(val_loader, desc="Validation", unit="batch") as progress_bar:
            for inputs, labels in progress_bar:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
                
                progress_bar.set_postfix({
                    'loss': f'{val_loss/val_total:.4f}',
                    'acc': f'{100*val_correct/val_total:.2f}%'
                })

        val_loss /= len(val_loader)
        val_acc = 100 * val_correct / val_total

        # Print epoch results
        print(f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}% | "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}%")

        # Learning rate scheduling
        scheduler.step(val_loss)

        # Save best model
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_model_state = model.state_dict().copy()
            patience_counter = 0
            print("[BEST] Model improved! Saving...")
        else:
            patience_counter += 1
            if patience_counter >= patience:
                print(f"\nEarly stopping! No improvement for {patience} epochs.")
                break

    # Load best model
    if best_model_state:
        model.load_state_dict(best_model_state)
    
    # Save Model
    print("\n" + "="*60)
    print("Saving model...")
    torch.save(model.state_dict(), save_path)
    print(f"[SUCCESS] Model saved to {save_path}")
    
    # Save Classes
    with open(classes_path, 'w') as f:
        json.dump(class_names, f)
    
    # Save Metadata
    metadata = {
        'model_type': model_type,
        'arch': 'MobileNetV2' if arch == 'mobilenet' else 'BasicCNN',
        'num_classes': len(class_names),
        'classes': class_names,
        'input_size': 224,
        'best_val_loss': float(best_val_loss),
        'epochs_trained': epoch + 1
    }
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"[SUCCESS] Classes saved to {classes_path}")
    print(f"[SUCCESS] Metadata saved to {metadata_path}")
    print("="*60)
    
    return True

def main():
    """Main menu."""
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        arch = sys.argv[2].lower() if len(sys.argv) > 2 else 'mobilenet'
        if mode == 'face':
            train_model('face', arch)
        elif mode == 'iris':
            train_model('iris', arch)
        elif mode == 'both':
            train_model('face', arch)
            train_model('iris', arch)
        else:
            print(f"Unknown mode: {mode}")
        return

    print("\n" + "="*60)
    print("MobileNetV2 Model Training")
    print("="*60)
    print(f"Dataset Location: {DATASET_ROOT}/face/ and {DATASET_ROOT}/iris/")
    print("Models will be saved to: " + MODELS_DIR)
    print("="*60)
    
    arch = 'mobilenet'
    while True:
        print("\n" + "="*60)
        print(f"Training Menu (Current Arch: {arch.upper()})")
        print("="*60)
        print("1. Train Face Model")
        print("2. Train Iris Model")
        print("3. Train Both Models")
        print(f"4. Switch Architecture (Current: {arch.upper()})")
        print("5. Exit")
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            train_model('face', arch)
        elif choice == '2':
            train_model('iris', arch)
        elif choice == '3':
            print(f"\nTraining Face Model ({arch})...")
            if train_model('face', arch):
                print(f"\nNow training Iris Model ({arch})...")
                train_model('iris', arch)
        elif choice == '4':
            arch = 'cnn' if arch == 'mobilenet' else 'mobilenet'
            print(f"Architecture switched to {arch.upper()}")
        elif choice == '5':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()

