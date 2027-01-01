"""Timing shared by LOOK, FIELD and extra instances. Caller supplies unwarped time."""
from core import *


def retime(i,t,d):
    if i==9:
        ticks=maxi(1,floor(2*d+.5))
        return tag(floor((t*120+.0001)/ticks)*ticks/120,'整张姿势共用同一时间')
    if i==10:
        # 120 reference ticks. At default duration the maximal drawing is shown
        # on exactly 2 frames including the impact frame, then recoils.
        count=tag(maxi(1,floor(2*d+.5)),'峰值帧数 · 含冲击帧')
        peak_end=(59+count)/120
        release=tag(sat((t-peak_end)/(1-peak_end)),'停帧后回弹')
        recoil=.28*release+.045*sin(TAU*release)*(1-release)
        return tag(mini(.5,sat(t))-recoil,'冲击位移 · 主体与放射碎片')
    if i in (12,60,72):
        # Do not clamp scene time to 0..1. Repeating here rather than on
        # individual branches also closes the coordinate path of kernel 09.
        return tag(fract(t/maxi(.1,d)),'循环相位 · 时长乘周期倍率')
    return t
