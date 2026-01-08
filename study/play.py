import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# 定义心形的参数方程
def heart_shape(t):
    x = 16 * np.sin(t)**3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return x, y

# 创建一个图形和轴
fig, ax = plt.subplots(figsize=(6, 6))
ax.set_xlim(-20, 20)
ax.set_ylim(-20, 20)
ax.axis('off')

# 初始化线条对象
line, = ax.plot([], [], color='red', linewidth=2)

# 动画初始化函数
def init():
    line.set_data([], [])
    return line,

# 动画更新函数
def update(frame):
    t = np.linspace(0, 2 * np.pi, 1000)
    x, y = heart_shape(t * frame / 100)  # 动态更新参数
    line.set_data(x, y)
    return line,

# 创建动画
ani = animation.FuncAnimation(fig, update, frames=100, init_func=init, blit=True, interval=50)

# 显示动画
plt.show()
