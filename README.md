# Standalone DVC Hands-On Lab (Windows + WSL Ubuntu)

A self-contained 3-stage pipeline (`prepare` -> `train` -> `evaluate`) with a 20-row CSV dataset (`data/raw/customers_sample.csv`) designed to practice **DVC data versioning**, **local DVC remotes & `--local` overrides**, **pipeline DAGs (`dvc.yaml` & `dvc.lock`)**, **incremental caching (`dvc repro`)**, and **time-travel across dataset/model versions**.

---

## Step 0: Copy & Extract into WSL Ubuntu Home Directory

Open your **WSL Ubuntu** terminal on Windows and copy the ZIP into `~/projects` (avoid running Linux tools inside `/mnt/c/...` for fast I/O and clean permissions):

```bash
mkdir -p ~/projects
cp /mnt/c/Users/$USER/Downloads/dvc-hands-on-lab-final.zip ~/projects/
# Note: If your Windows username differs from your WSL username, replace $USER with your Windows folder name.

cd ~/projects
unzip dvc-hands-on-lab-final.zip
cd dvc-hands-on-lab-final
```

---

## Step 1: Create Virtual Environment & Install Packages

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 2: Initialize Git, DVC, and Local Remote Storage (`myremote`)

```bash
git init
git config user.name "Your Name"
git config user.email "you@example.com"

dvc init

# Create a local folder outside the repo to act as DVC remote storage (simulates S3/GCS)
mkdir -p ~/dvc-local-remote
dvc remote add -d myremote ~/dvc-local-remote

# Optional: practice machine-specific override stored in .dvc/config.local (ignored by Git)
dvc remote modify --local myremote url ~/dvc-local-remote

git add .
git commit -m "Initial project setup with Git and DVC"
```

---

## Step 3: Track Raw Dataset v1 (`dvc add` & `dvc push`)

```bash
dvc add data/raw/customers_sample.csv

# Inspect the generated MD5 pointer file and .gitignore entry
cat data/raw/customers_sample.csv.dvc
cat data/raw/.gitignore

git add data/raw/customers_sample.csv.dvc data/raw/.gitignore
git commit -m "Track raw dataset v1 (20 rows) with DVC"

dvc push
dvc status
dvc status -r myremote
```

---

## Step 4: Inspect DAG & Run Pipeline (`dvc repro`)

```bash
dvc dag            # Visualize: customers_sample.csv.dvc -> prepare -> train -> evaluate
dvc repro          # Execute all 3 stages and create dvc.lock
dvc metrics show   # Display roc_auc, f1, accuracy, test_rows

git add dvc.lock metrics/eval.json
git commit -m "Run baseline DVC pipeline v1"
dvc push
```

---

## Step 5: Test Incremental Caching & Parameter Diffs

1. Run `dvc repro` immediately with no changes:
   ```bash
   dvc repro
   # All 3 stages are skipped!
   ```
2. Update `train.C` in `params.yaml` from `1.0` to `0.1`:
   ```bash
   sed -i 's/C: 1.0/C: 0.1/' params.yaml
   dvc status        # Shows train stage params changed
   dvc repro         # Skips 'prepare', reruns 'train' and 'evaluate'!
   dvc params diff   # Shows train.C: 1.0 -> 0.1
   dvc metrics diff  # Compares new metrics against last Git commit
   ```
3. Commit the parameter tuning run:
   ```bash
   git add params.yaml dvc.lock metrics/eval.json
   git commit -m "Tune LogisticRegression C=0.1"
   dvc push
   ```

---

## Step 6: Version Dataset v2 & Time-Travel (`git checkout` + `dvc checkout`)

1. Append 4 new rows to `data/raw/customers_sample.csv`:
   ```bash
   cat << 'EOF' >> data/raw/customers_sample.csv
   1021,4,88.00,4,month-to-month,1
   1022,50,40.50,0,two-year,0
   1023,7,79.90,3,month-to-month,1
   1024,33,47.00,1,one-year,0
   EOF
   ```
2. Update DVC data tracking and rerun the pipeline:
   ```bash
   dvc add data/raw/customers_sample.csv
   dvc repro
   git add data/raw/customers_sample.csv.dvc dvc.lock metrics/eval.json
   git commit -m "Dataset v2 (24 rows) and updated model"
   dvc push
   ```
3. Time-travel back to Dataset v1 (`HEAD~2`) and restore matching data & model:
   ```bash
   git checkout HEAD~2
   dvc checkout
   wc -l data/raw/customers_sample.csv   # Back to 21 lines (header + 20 rows)!
   dvc metrics show                      # Restored to v1 metrics

   # Return to latest branch commit
   git checkout -
   dvc checkout
   ```
