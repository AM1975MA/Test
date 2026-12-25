SeedRandom[20261225];x=N[LOG_INPUT/10^10];n=55;b=20000;y=1676/365.2425;
idx=Take[#,n]& /@ (1+Mod[KroneckerProduct[RandomInteger[{0,n-1},{b,10}],{1,1,1,1,1,1}]+ConstantArray[Flatten[ConstantArray[Range[0,5],10]],b],n]);
w=N[BinCounts[#,{1,56,1}]& /@ idx];
growth[z_]:=100 (Exp[z/y]-1);
dif[g_]:=g[[{2,3,4,6,7,8,10,11,12}]]-g[[{1,1,1,5,5,5,9,9,9}]];
obs=growth[Total /@ x];d=dif[obs];z=dif[growth[Transpose[w.Transpose[x]]]];sd=StandardDeviation /@ z;
crit=Quantile[Max /@ Transpose[Abs[MapThread[(#1-#2)/#3&,{z,d,sd}]]],.95];
{obs,d,d-crit sd,d+crit sd}
