from parser import get_usd_history
from database import create_connection, create_table, save_usd_history, get_last_date, read_usd_history
from datetime import datetime,timedelta
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import mplcursors
import matplotlib.dates as mdates
today=datetime.today()
connection=create_connection()
create_table(connection)
last_date=get_last_date(connection)
if last_date is not None:
    last_date=datetime.strptime(last_date,"%Y-%m-%d")
    start_date=last_date+timedelta(days=1)
else:
    start_date=datetime(2020,1,1)
if start_date<=today:
    history=get_usd_history(start_date,today)
    save_usd_history(connection,history)
else:
    print("Новых дат нет")
usd_records=read_usd_history(connection)
dates=[]
rates=[]
for record in usd_records:
    dates.append(record[0])
    rates.append(record[2])
weekly_data=defaultdict(list)
monthly_data=defaultdict(list)
for record in usd_records:
    date=datetime.strptime(record[0],"%Y-%m-%d")
    rate=record[2]
    year,week,_=date.isocalendar()
    week_key=(year,week)
    month_key=(date.year,date.month)
    weekly_data[week_key].append((date,rate))
    monthly_data[month_key].append((date,rate))
    weekly_dates=[]
    weekly_rates=[]
    for records in weekly_data.values():
        date,rate=records[-1]
        weekly_dates.append(date)
        weekly_rates.append(rate)
    monthly_dates=[]
    monthly_rates=[]
    for records in monthly_data.values():
        date,rate=records[-1]
        monthly_dates.append(date)
        monthly_rates.append(rate)
connection.close()
plot_dates=[
    datetime.strptime(date,"%Y-%m-%d")
    for date in dates
]
fig, ax = plt.subplots(figsize=(12, 6))

line, = ax.plot(plot_dates, rates)
cursor = mplcursors.cursor(line, hover=True)

@cursor.connect("add")
def on_add(sel):
    x, y = sel.target
    date = mdates.num2date(x).strftime("%d.%m.%Y")
    sel.annotation.set_text(
        f"Date: {date}\nRate: {y:.2f} RUB"
    )
    sel.annotation.get_bbox_patch().set(
        facecolor="white",
        alpha=0.9
    )
ax.margins(x=0)

current_rate = rates[-1]

current_line = ax.axhline(
    y=current_rate,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"Last published rate: {current_rate:.2f} RUB"
)

ax.legend()

ax.set_title("USD Exchange Rate — Daily")
ax.set_xlabel("Date")
ax.set_ylabel("RUB")
ax.grid(True,alpha=0.3)
fig.subplots_adjust(
    left=0.07,
    right=0.98,
    top=0.90,
    bottom=0.22
)
nav_limits={
    "x":None,
    "y":None,
    "updating":False
}
def update_graph(dates, values, period):
    line.set_data(dates, values)
    ax.set_title(f"USD Exchange Rate — {period}")
    ax.relim()
    ax.autoscale_view()
    nav_limits["x"] = ax.get_xlim()
    nav_limits["y"] = ax.get_ylim()
    fig.canvas.draw_idle()


def limit_navigation(ax):
    if nav_limits["updating"]:
        return
    if nav_limits["x"] is None:
        return
    nav_limits["updating"] = True
    def clamp(current, bounds):
        lower, upper = bounds
        full_range = upper - lower
        min_range = full_range * 0.01
        current_min, current_max = current
        center = (current_min + current_max) / 2
        current_range = current_max - current_min
        current_range = max(min_range, min(current_range, full_range))
        new_min = center - current_range / 2
        new_max = center + current_range / 2
        if new_min < lower:
            new_min = lower
            new_max = lower + current_range
        if new_max > upper:
            new_max = upper
            new_min = upper - current_range
        return new_min, new_max
    ax.set_xlim(clamp(ax.get_xlim(), nav_limits["x"]))
    ax.set_ylim(clamp(ax.get_ylim(), nav_limits["y"]))
    nav_limits["updating"] = False




dark_mode = False


def toggle_theme(event):
    global dark_mode
    dark_mode = not dark_mode
    if dark_mode:
        bg_color = "#222222"
        text_color = "white"
        grid_color = "#777777"
        line_color = "#00BFFF"
    else:
        bg_color = "white"
        text_color = "black"
        grid_color = "gray"
        line_color = "#00A6B2"
    fig.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)
    ax.title.set_color(text_color)
    ax.xaxis.label.set_color(text_color)
    ax.yaxis.label.set_color(text_color)
    ax.tick_params(colors=text_color)
    for spine in ax.spines.values():
        spine.set_color(text_color)
    for grid_line in ax.get_xgridlines() + ax.get_ygridlines():
        grid_line.set_color(grid_color)
    line.set_color(line_color)
    if dark_mode:
        current_line.set_color("#FF7777")
    else:
        current_line.set_color("red")
    legend = ax.get_legend()
    legend.get_frame().set_facecolor(bg_color)
    legend.get_frame().set_edgecolor(text_color)
    for text_item in legend.get_texts():
        text_item.set_color(text_color)
    btn_theme.label.set_text(
        "Light Mode" if dark_mode else "Dark Mode"
    )
    buttons = [btn_day, btn_week, btn_month, btn_theme]
    for btn in buttons:
        btn.color = bg_color
        btn.hovercolor = grid_color
        btn.ax.set_facecolor(bg_color)
        btn.ax.patch.set_facecolor(bg_color)
        btn.ax.spines.values()
        for spine in btn.ax.spines.values():
            spine.set_edgecolor(text_color)
        btn.label.set_color(text_color)
        btn.label.set_fontsize(11)
        fig.canvas.draw()

ax_day = fig.add_axes([0.25, 0.05, 0.15, 0.075])
ax_week = fig.add_axes([0.43, 0.05, 0.15, 0.075])
ax_month = fig.add_axes([0.61, 0.05, 0.15, 0.075])
btn_day = Button(ax_day, "Day")
btn_week = Button(ax_week, "Week")
btn_month = Button(ax_month, "Month")
ax_theme = fig.add_axes([0.79, 0.05, 0.15, 0.075])
btn_theme = Button(ax_theme, "Dark Mode")
btn_day.on_clicked(
    lambda event: update_graph(plot_dates, rates, "Daily")
)
btn_week.on_clicked(
    lambda event: update_graph(weekly_dates, weekly_rates, "Weekly")
)
btn_month.on_clicked(
    lambda event: update_graph(monthly_dates, monthly_rates, "Monthly")
)
fig.autofmt_xdate()
nav_limits["x"] = ax.get_xlim()
nav_limits["y"] = ax.get_ylim()
ax.callbacks.connect("xlim_changed", limit_navigation)
ax.callbacks.connect("ylim_changed", limit_navigation)
ax_theme = fig.add_axes([0.79, 0.05, 0.15, 0.075])
btn_theme = Button(ax_theme, "Dark Mode")

btn_theme.on_clicked(toggle_theme)
plt.show()