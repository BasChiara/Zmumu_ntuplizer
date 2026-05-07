# Ntuplizer for $Z\to \mu\mu$
## One time setup

Create the working directory and switch to singularity. Python version () and ROOT 6.14/09.
```
mkdir flattuplizer
cd flattuplizer
cmssw-el7
```
```
cmsrel CMSSW_10_6_27
cd CMSSW_10_6_27/src/
cmsenv
git cms-init
git clone https://github.com/cms-nanoAOD/nanoAOD-tools.git PhysicsTools/NanoAODTools
scram b -j 8
```

# Run the ntuplizer
```
 python2 $CMSSW_BASE/src/PhysicsTools/NanoAODTools/scripts/nano_postproc.py output root://cms-xrd-global.cern.ch/ --bi $CMSSW_BASE/src/Zmumu_ntuplizer/flattener/scripts/keep_in.txt --bo $CMSSW_BASE/src/Zmumu_ntuplizer/flattener/scripts/keep_out.txt -c "(HLT_IsoMu24 || HLT_IsoMu27)" -I Zmumu_ntuplizer.flattener.analyzer analysis_mc2018
```
