# Quick Start - 3 Steps to Success

## ⚡ 5 Minute Setup

### Step 1: Install Dependencies (2 min)
```bash
pip install -r requirements.txt
```

### Step 2: Collect Dataset (2-3 min)
```bash
python dataset.py
# Choose: 1 (Collect new dataset)
# Enter name: john
# Wait for 50 samples to auto-capture
# Repeat for at least 2 people
```

### Step 3: Train Model (5-10 min on GPU)
```bash
python trainer.py
# Choose: 3 (Train both models)
# Wait for training to complete
```

### Step 4: Test Model (1 min)
```bash
python test.py
# Choose: 1 (Test Face Model on Webcam)
# Position your face and see predictions
# Press 'q' to quit
```

---

## 📂 File Locations After Setup

```
✅ Dataset collected in:  dataset/face/  and  dataset/iris/
✅ Models saved in:  models/  folder
✅ Ready to test with:  test.py
```

---

## 🎯 What Each Script Does

| Script | Purpose | Command |
|--------|---------|---------|
| `dataset.py` | Collect live face & iris images | `python dataset.py` |
| `trainer.py` | Train MobileNet models | `python trainer.py` |
| `test.py` | Test on webcam or images | `python test.py` |
| `verify_setup.py` | Check installation | `python verify_setup.py` |

---

## ✨ That's It!

You now have a **working biometric authentication system**!

### 🔄 Workflow Cycle:
1. **COLLECT** → Dataset
2. **TRAIN** → Models  
3. **TEST** → Real-time predictions

### ⚙️ To Improve Accuracy:
- Collect 100+ samples per person
- Use varied lighting and angles
- Train for 30+ epochs
- Check confidence scores (should be >70%)

---

## 🆘 Common Commands

```bash
# If everything fails, reinstall:
pip install --upgrade pip
pip install -r requirements.txt

# Check GPU availability:
python -c "import torch; print(torch.cuda.is_available())"

# Verify packages:
python verify_setup.py
```

---

**Questions?** → See `SETUP.md` for detailed guide
