import json, numpy as np, os
B="/home/hlamm/Desktop/QC/discrete_gates/s108_qudits/denis_data/Data and codes/"
P={'Z3':'Calcolo_FFT_27/FFT_Z3/10','T27':'Calcolo_FFT_27/Twiddle Delta27/10','DFT27':'Calcolo_FFT_27/dft delta 27/20',
 'T54':'Calcolo_FFT_54/twiddle_54_ft/10','PHI54':'Calcolo_FFT_54/FFT_54_phase/10','DFT54':'Calcolo_FFT_54/dft (on ququart: Hadamard)/1',
 'U':'Calcolo_FFT_108/twiddle_108_u_gate/10','V':'Calcolo_FFT_108/twiddle_108_v_gate/10','Vb':'Calcolo_FFT_108/twiddle_108_v_inverse_gate/10',
 'DFT108':'Calcolo_FFT_108/dft ququart gate hadamard/1'}
def load(k):
    d=json.load(open(B+P[k]+'/target_su27.json'))
    M=np.array(d['real'])+1j*np.array(d['imag'])
    return M,d.get('metadata')
