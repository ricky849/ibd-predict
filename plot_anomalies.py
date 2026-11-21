import pandas as pd
import matplotlib.pyplot as plt
import os

df = pd.read_csv("data/daily_features.csv")
anomalies = pd.read_csv("data/flagged_anomalies.csv")

df["date"] = pd.to_datetime(df["date"])
anomalies["date"] = pd.to_datetime(anomalies["date"])

fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
fig.suptitle("IBD Early-Warning Anomaly Detection (4-Year Apple Watch Data)", fontsize=16, fontweight="bold")

ax1.plot(df["date"], df["rhr_7day_avg"], color="#1f77b4", label="7-Day Avg RHR", linewidth=1.5)
ax1.axhline(df["rhr_7day_avg"].mean(), color="gray", linestyle="--", alpha=0.7, label=f"Baseline ({df['rhr_7day_avg'].mean():.1f} BPM)")
ax1.scatter(anomalies["date"], anomalies["rhr_7day_avg"], color="red", s=60, zorder=5, label="Flare Warning Flag (Z >= +1.5)")
ax1.set_ylabel("Resting HR (BPM)", fontsize=11)
ax1.set_title("Resting Heart Rate Spike Detection", fontsize=12)
ax1.legend(loc="upper left")
ax1.grid(True, linestyle=":", alpha=0.6)

ax2.plot(df["date"], df["hrv_7day_avg"], color="#2ca02c", label="7-Day Avg HRV", linewidth=1.5)
ax2.axhline(df["hrv_7day_avg"].mean(), color="gray", linestyle="--", alpha=0.7, label=f"Baseline ({df['hrv_7day_avg'].mean():.1f} ms)")
ax2.scatter(anomalies["date"], anomalies["hrv_7day_avg"], color="red", s=60, zorder=5, label="Suppressed HRV Flag (Z <= -1.5)")
ax2.set_ylabel("HRV (ms)", fontsize=11)
ax2.set_title("Autonomic Nervous System Stress (HRV Suppression)", fontsize=12)
ax2.legend(loc="upper left")
ax2.grid(True, linestyle=":", alpha=0.6)

ax3.plot(df["date"], df["total_steps"], color="#ff7f0e", alpha=0.5, label="Daily Step Count", linewidth=0.8)
ax3.axhline(df["total_steps"].mean(), color="gray", linestyle="--", alpha=0.7, label=f"Baseline ({df['total_steps'].mean():.0f} steps)")
ax3.scatter(anomalies["date"], anomalies["total_steps"], color="red", s=40, zorder=5, label="Activity on Flagged Days")
ax3.set_ylabel("Steps / Day", fontsize=11)
ax3.set_xlabel("Date", fontsize=12)
ax3.set_title("Activity Control (Exercise-Induced Tachycardia Filter)", fontsize=12)
ax3.legend(loc="upper left")
ax3.grid(True, linestyle=":", alpha=0.6)

plt.tight_layout()

os.makedirs("assets", exist_ok=True)
output_path = "assets/detected_anomalies_plot.png"
plt.savefig(output_path, dpi=300)
print(f"[+] Multi-panel anomaly plot saved successfully to {output_path}")
plt.show()