# IBD Predict

An early-warning tool that uses Apple Watch data (resting heart rate, HRV, and steps) to catch Inflammatory Bowel Disease (Crohn's and Ulcerative Colitis) flare-ups before symptoms get severe.

![Dashboard Preview](assets/dashboard_preview.png)

---

## Why I Built This
I started this project for my sister, who has Ulcerative Colitis. With IBD, flare-ups often feel like they hit out of nowhere, and tests like colonoscopies or stool samples only happen every few months or years. 

Medical research shows that active gut inflammation causes resting heart rate to rise (Feuerstein & Cheifetz, 2014). Since an Apple Watch tracks resting heart rate, HRV, and steps every day, I wanted to see if wearable data could spot the early signs of a flare-up passively.

---

## How It Works

![Biomarker Architecture](assets/biomarker_diagram.png)

Instead of using a generic medical cutoff likw "alert if heart rate > 90 BPM", this project uses **Z-scores** ($Z = \frac{x - \mu}{\sigma}$) to measure changes against a person's own normal baseline:

1. **Calculates Personal Baselines:** Finds the patient's normal resting heart rate, HRV, and daily steps using 7-day rolling averages.
2. **Checks for Anomaly Clusters:** Flags a day if:
   - Resting heart rate is unusually high ($Z \ge +1.5$)
   - HRV is unusually low ($Z \le -1.5$, showing stress on the nervous system)
   - Steps are normal or low ($Z \le +0.5$, making sure the heart rate spike wasn't just from a hard workout)
3. **Interactive Dashboard:** A local Streamlit web app (`app.py`) where you can adjust the sensitivity slider and see the flagged dates over time.

---

## Results on 864 Days of Watch Data

![Anomaly Detection Plot](assets/detected_anomalies_plot.png)

- **Baselines:** Normal resting HR was 73.3 BPM, normal HRV was 34.7 ms, and average steps were ~7,100 steps/day.
- **Detections:** The algorithm flagged **4 days** out of nearly 3 years, tightly clustered into two real episodes in late 2021 (September and November).
- **Workout Filter:** On days with heavy exercise in mid-2022 (where steps reached 25,000–32,000 in a day), the step-gate successfully prevented false alarms.

---

## How to Run It

```bash
# Clone the repo
git clone https://github.com/ricky849/ibd-predict.git
cd ibd-predict

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py