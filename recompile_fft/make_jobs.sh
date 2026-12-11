#!/bin/bash
# jobs.txt: "TARGET L" per line. Corrected targets first (descending L, longest first), then the
# reproduction runs on targets that were already right (fft_z3, H on b), then the Phi_D27 SNAP check.
{
for L in 120 110 105 100 90 80 75 70 65 60 59 58 50 40 30 20 15; do
  for t in tw27 dft27; do
    case "$t:$L" in
      tw27:120|tw27:110|tw27:105|tw27:100|tw27:90|tw27:75|tw27:70|tw27:60|tw27:50|tw27:40|tw27:30|tw27:20|tw27:15) echo "$t $L";;
      dft27:80|dft27:75|dft27:70|dft27:65|dft27:60|dft27:59|dft27:58) echo "$t $L";;
    esac
  done
done
for L in 20 15 12 10 8 6 5 4 3 2 1; do
  for t in tw54:3,4,6,8,10,15,20 U:1,2,4,5,10,12,15 V:1,2,4,10,12,15 Vbar:1,2,4,5,6,10; do
    n=${t%%:*}; ls=,${t#*:},; [[ $ls == *,$L,* ]] && echo "$n $L"
  done
done
for L in 50 40 35 30 25 20 15; do echo "fft_z3 $L"; done
for L in 6 5 4 3 2 1; do echo "H_bhi $L"; done
for L in 5 4 3 2 1; do echo "H_blo $L"; done
echo "phi27 1"
} > jobs.txt
wc -l jobs.txt
