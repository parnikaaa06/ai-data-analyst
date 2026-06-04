import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
from sklearn.linear_model import LinearRegression
from datetime import datetime

# Paths
base = os.path.dirname(__file__)
csv_path = os.path.join(base, 'sample_data', 'sales_sample.csv')
out_dir = os.path.join(base, 'analysis_output')
os.makedirs(out_dir, exist_ok=True)

# Read
df = pd.read_csv(csv_path, parse_dates=['date'])
# Consider only completed orders
df = df[df['status']=='complete'].copy()

# Aggregate monthly revenue
df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()
monthly = df.groupby('month')['revenue'].sum().reset_index()
monthly = monthly.sort_values('month')

# Prepare data for plotting and model
monthly['month_idx'] = range(1, len(monthly)+1)
X = monthly[['month_idx']].values
y = monthly['revenue'].values

# Simple linear regression forecast
model = LinearRegression()
model.fit(X, y)
next_idx = [[monthly['month_idx'].iloc[-1] + 1]]
pred_next = float(model.predict(next_idx)[0])

# Plot
plt.figure(figsize=(8,4))
plt.plot(monthly['month'], monthly['revenue'], marker='o', label='Actual')
# plot forecast point
next_month = monthly['month'].iloc[-1] + pd.offsets.MonthBegin(1)
plt.plot([next_month], [pred_next], marker='X', color='red', label='Forecast')
# regression line
xs = pd.date_range(start=monthly['month'].iloc[0], periods=len(monthly)+1, freq='MS')
xs_idx = [[i] for i in range(1, len(monthly)+2)]
ys_line = model.predict(xs_idx)
plt.plot(xs, ys_line, linestyle='--', color='gray', label='Trend')

plt.title('Monthly Revenue')
plt.xlabel('Month')
plt.ylabel('Revenue')
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

png_path = os.path.join(out_dir, 'monthly_revenue.png')
plt.savefig(png_path)

# Summary
summary = []
summary.append(f"Months analyzed: {len(monthly)}")
summary.append('\nMonthly totals:')
for _, row in monthly.iterrows():
    summary.append(f" - {row['month'].strftime('%Y-%m')}: ${row['revenue']:.2f}")
summary.append(f"\nForecast for {next_month.strftime('%Y-%m')}: ${pred_next:.2f}")

# Simple anomaly detection: months with revenue outside 1.5*IQR
q1 = monthly['revenue'].quantile(0.25)
q3 = monthly['revenue'].quantile(0.75)
iqr = q3 - q1
lower = q1 - 1.5*iqr
upper = q3 + 1.5*iqr
anoms = monthly[(monthly['revenue']<lower)|(monthly['revenue']>upper)]
if not anoms.empty:
    summary.append('\nAnomalies detected:')
    for _, row in anoms.iterrows():
        summary.append(f" - {row['month'].strftime('%Y-%m')}: ${row['revenue']:.2f}")
else:
    summary.append('\nNo strong anomalies detected using IQR rule.')

# Interpretation
slope = model.coef_[0]
summary.append('\nInterpretation:')
if slope > 0:
    summary.append(' - Upward trend detected (positive slope).')
elif slope < 0:
    summary.append(' - Downward trend detected (negative slope).')
else:
    summary.append(' - No clear linear trend detected.')

summary.append('\nRecommendation:')
summary.append(' - Investigate marketing or product changes in months with spikes/dips.')
summary.append(' - Use this forecast as a baseline; adopt more advanced forecasting for larger datasets (ARIMA/Prophet).')

# Write summary
txt_path = os.path.join(out_dir, 'monthly_revenue_summary.txt')
with open(txt_path, 'w') as f:
    f.write('\n'.join(summary))

print('PNG:', png_path)
print('Summary:', txt_path)
print('\n'.join(summary))
