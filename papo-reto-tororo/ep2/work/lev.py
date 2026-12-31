# nível da fala (banda 180-3800 Hz) usado por edl.py para achar as pausas
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
y,sr=sf.read('fala16.wav'); y=sosfilt(butter(4,[180,3800],'band',fs=sr,output='sos'),y)
np.save('lev.npy',20*np.log10(np.sqrt(np.convolve(y**2,np.ones(480)/480,'same'))[::160]+1e-6))
