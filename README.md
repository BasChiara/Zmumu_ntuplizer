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
