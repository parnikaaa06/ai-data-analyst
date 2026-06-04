import csv
from datetime import datetime
import os

base = os.path.dirname(__file__)
csv_path = os.path.join(base, 'sample_data', 'sales_sample.csv')
out_dir = os.path.join(base, 'analysis_output')
os.makedirs(out_dir, exist_ok=True)

# Read CSV and aggregate revenue by month for 'complete' status
monthly = {}
with open(csv_path, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        status = row.get('status','').strip().lower()
        if status != 'complete':
            continue
        date = datetime.strptime(row['date'], '%Y-%m-%d')
        month = datetime(date.year, date.month, 1)
        revenue = float(row.get('revenue') or 0)
        monthly[month] = monthly.get(month, 0.0) + revenue

# Sort months
months = sorted(monthly.keys())
if not months:
    raise SystemExit('No complete orders found in dataset')
values = [monthly[m] for m in months]

# Convert months to numeric indices (1..n)
x = [i+1 for i in range(len(values))]
y = values
n = len(x)

# Simple linear regression (least squares)
mean_x = sum(x)/n
mean_y = sum(y)/n
num = sum((xi-mean_x)*(yi-mean_y) for xi,yi in zip(x,y))
den = sum((xi-mean_x)**2 for xi in x)
if den == 0:
    slope = 0.0
else:
    slope = num/den
intercept = mean_y - slope*mean_x
next_x = x[-1] + 1
pred_next = intercept + slope*next_x

# Prepare SVG
width = 800
height = 400
padding = 60
plot_w = width - 2*padding
plot_h = height - 2*padding

min_y = min(y + [pred_next])
max_y = max(y + [pred_next])
if max_y == min_y:
    max_y = min_y + 1.0

def to_px(ix, val):
    # ix is 0-based index
    px = padding + (ix/(len(x))) * plot_w
    # invert y
    py = padding + (1 - (val - min_y)/(max_y - min_y)) * plot_h
    return px, py

# Build SVG content
svg_lines = []
svg_lines.append(f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">')
svg_lines.append('<rect width="100%" height="100%" fill="#ffffff"/>')
# axes
svg_lines.append(f'<line x1="{padding}" y1="{padding}" x2="{padding}" y2="{height-padding}" stroke="#000"/>')
svg_lines.append(f'<line x1="{padding}" y1="{height-padding}" x2="{width-padding}" y2="{height-padding}" stroke="#000"/>')

# y ticks
for i in range(6):
    val = min_y + (i/5)*(max_y-min_y)
    _, py = to_px(0, val)
    svg_lines.append(f'<line x1="{padding-5}" y1="{py}" x2="{padding}" y2="{py}" stroke="#000"/>')
    svg_lines.append(f'<text x="{padding-10}" y="{py+4}" font-size="12" text-anchor="end">${val:,.0f}</text>')

# x labels
for ix, m in enumerate(months):
    px, py = to_px(ix, min_y)
    label = m.strftime('%Y-%m')
    svg_lines.append(f'<text x="{px}" y="{height-padding+20}" font-size="12" text-anchor="middle">{label}</text>')

# plot actual points and lines
points = []
for ix, val in enumerate(y):
    px, py = to_px(ix, val)
    points.append((px, py))
# line path
path = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px,py in points)
svg_lines.append(f'<path d="{path}" fill="none" stroke="#1f77b4" stroke-width="2"/>')
# points
for px,py in points:
    svg_lines.append(f'<circle cx="{px}" cy="{py}" r="4" fill="#1f77b4"/>')

# trend line across extended range (including forecast)
trend_points = []
for ix in range(len(x)+1):
    val = intercept + slope*(ix+1)
    px = padding + (ix/len(x)) * plot_w
    py = padding + (1 - (val - min_y)/(max_y - min_y)) * plot_h
    trend_points.append((px,py))
trend_path = 'M ' + ' L '.join(f'{px:.1f} {py:.1f}' for px,py in trend_points)
svg_lines.append(f'<path d="{trend_path}" fill="none" stroke="#888" stroke-dasharray="6" stroke-width="1.5"/>')

# forecast marker
fx, fy = to_px(len(x), pred_next)
svg_lines.append(f'<rect x="{fx-6}" y="{fy-6}" width="12" height="12" fill="#d62728"/>')
svg_lines.append(f'<text x="{fx+10}" y="{fy-10}" font-size="12" fill="#d62728">Forecast: ${pred_next:,.2f}</text>')

svg_lines.append(f'<text x="{width/2}" y="20" font-size="16" text-anchor="middle">Monthly Revenue Trend</text>')
svg_lines.append('</svg>')

svg_path = os.path.join(out_dir, 'monthly_revenue.svg')
with open(svg_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(svg_lines))

# Simple anomaly detection using IQR
vals = y
sorted_vals = sorted(vals)
q1 = sorted_vals[max(0, int(0.25*(n-1)))]
q3 = sorted_vals[min(n-1, int(0.75*(n-1)))]
iqr = q3 - q1
lower = q1 - 1.5*iqr
upper = q3 + 1.5*iqr
anoms = [(months[i], vals[i]) for i in range(n) if vals[i] < lower or vals[i] > upper]

# Write summary
lines = []
lines.append(f'Months analyzed: {n}')
lines.append('Monthly totals:')
for m,v in zip(months, vals):
    lines.append(f' - {m.strftime("%Y-%m")}: ${v:,.2f}')
lines.append(f'')
lines.append(f'Forecast for { (months[-1].replace(day=1)).strftime("%Y-%m") } next month: ${pred_next:,.2f}')
lines.append('')
if anoms:
    lines.append('Anomalies detected:')
    for m,v in anoms:
        lines.append(f' - {m.strftime("%Y-%m")}: ${v:,.2f}')
else:
    lines.append('No strong anomalies detected using simple IQR rule.')

if slope>0:
    lines.append('Interpretation: Upward trend detected (positive linear slope).')
elif slope<0:
    lines.append('Interpretation: Downward trend detected (negative linear slope).')
else:
    lines.append('Interpretation: No clear linear trend detected.')

lines.append('Recommendations:')
lines.append(' - Monitor months with spikes/dips; correlate with promos or product launches.')
lines.append(' - For longer-term forecasting use ARIMA/Prophet with more data.')

txt_path = os.path.join(out_dir, 'monthly_revenue_summary.txt')
with open(txt_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print('SVG saved to:', svg_path)
print('Summary saved to:', txt_path)
print('\n'.join(lines))
