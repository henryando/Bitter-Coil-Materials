import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

# Option A: Use a specific font name
plt.rcParams['font.family'] = 'Helvetica Neue'

resistance = 0.0074 # resistance of C1 coil in ohms

# load data
data = pd.read_csv('C1 Thermal 6_10_26.csv', header=None).values
# print(data)

currents = data[1:-2, 0]
currents = np.array([float(x[:-1]) for x in currents]) # convert to float
print(f"currents = {currents}")
names = data[0, 1:]
print(f"names = {names}")
temps = np.asarray(data[1:-2, 1:], dtype=np.float64) # convert to numpy array of floats
# show data for debug 
print(f"dtype of temps: {temps.dtype}")
print(f"temps = {temps}")

powers = resistance*currents**2 # convert current to units of power
deltaT = temps[:, 1:] - temps[:, :1] # convert to delta T
labels = names[1:] # get labels for delta T data

# print(f"deltaT: {deltaT}")

inds = 1+np.argsort(deltaT[-1,1:])[::-1] # get indices to sort by delta T 
print(f"inds = {inds}")

deltaT[:,1:] = deltaT[:,inds] # sort data by inds
labels = np.array(labels) # get labels for sorted data
labels[1:] = labels[inds] # sort labels by inds 


# print(f"dtype of deltaT: {deltaT.dtype}")
# print(f"dtype of powers: {powers.dtype}")

# helper function to lighten colors
def lighten_color(color, amount=0.5):
    import matplotlib.colors as mc
    import colorsys
    try:
        c = mc.cnames[color]
    except:
        c = color
    c = colorsys.rgb_to_hls(*mc.to_rgb(c))
    return colorsys.hls_to_rgb(c[0], 1 - amount * (1 - c[1]), c[2])

plt.figure(figsize=(4,16/5))
colors = ['C7', 'C2', 'C3', 'C4', 'C5', 'C6', 'C1']
markers = ['s', 'D', '^', 'v', '<', '>', 'o']
# invert order of colors and markers so that the most important data set (bus bars) is plotted on top
colors = colors[::-1]
markers = markers[::-1]

coeffs = np.zeros((2, len(labels)))

for j in range(len(labels)):
    # plot linear regression line for each data set
    coeffs[:,j] = np.polyfit(powers, deltaT[:,j], 1)
    print(f"label = {labels[j]}, slope = {coeffs[0,j]}, intercept = {coeffs[1,j]}")

offset = np.mean(coeffs[1,:]) # calculate average intercept to offset all lines to pass through origin
x = np.linspace(0, 1000, 100)

for j in range(len(labels)):
    y = coeffs[0,j]*x + coeffs[1,j]
    plt.plot(x, y-offset, color=colors[j], linestyle='-', linewidth=1)

for j in range(len(labels)):
    plt.plot(powers[1:],deltaT[1:,j]-offset,markers[j], color=colors[j], 
             markerfacecolor=lighten_color(colors[j], 0.5),
             linewidth=1, label=labels[j])
    

# plt.legend(loc='upper left')
plt.xlabel('Power (W)')
plt.ylabel(r'Temperature increase (°C)')
plt.xlim(0, 950)
plt.ylim(-0.3,9)

plt.xticks(np.arange(0, 901, 150))
ax = plt.gca()
print(resistance)
topax = ax.secondary_xaxis('top', functions=(lambda x, r=resistance: np.sqrt(x/r), 
                                            lambda x, r=resistance: x**2*r))
topax.set_xlabel('Current (A)')
topax.set_xticks(currents)
topax.tick_params(axis='x', direction='in')
plt.tick_params(axis='both', direction='in')
target_x = (1000/3.18)**2*resistance
ax.annotate(
    f"B = 1000 G",
    xy=(target_x, 1),                   # Arrow tip on the bottom x-axis spine
    xytext=(target_x, 1.08),           # Text/tail position below the axis
    xycoords=ax.get_xaxis_transform(),  # x in data units, y in axes fraction (0 to 1)
    ha="center",
    va="bottom",
    arrowprops=dict(arrowstyle="-|>", color="grey", lw=1.5),
    color="grey",
    clip_on=False                       # Ensures arrow/text outside the plot aren't cut off
)
# save figure as pdf
plt.savefig('tempfig.pdf')