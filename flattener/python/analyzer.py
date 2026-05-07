#!/usr/bin/env python
import os, sys, math
import ROOT
ROOT.PyConfig.IgnoreCommandLineOptions = True
from importlib import import_module
#import correctionlib as _core

from PhysicsTools.NanoAODTools.postprocessing.framework.eventloop import Module
from PhysicsTools.NanoAODTools.postprocessing.framework.datamodel import Collection

### Proton selector be replaced by preprocessing module
from Zmumu_ntuplizer.flattener.object_selector import ElectronSelector, MuonSelector, TauSelector, GenParticleSelector

class Analysis(Module):
    def __init__(self, isMC, year):
        self.isMC          = isMC
        self.year          = year

        cmssw=os.environ['CMSSW_BASE']

        pass

    def beginJob(self):
        pass

    def endJob(self):
        pass

    def beginFile(self, inputFile, outputFile, inputTree, wrappedOutputTree):
    
        self.out = wrappedOutputTree

	# declare branches
        # muons
        self.out.branch("nMu",              "I")
        self.out.branch("mu_pt",            "F",  lenVar = "nMu")
        self.out.branch("mu_eta",           "F",  lenVar = "nMu")
        self.out.branch("mu_phi",           "F",  lenVar = "nMu")
        self.out.branch("mu_dxy",           "F",  lenVar = "nMu")
        self.out.branch("mu_dz",            "F",  lenVar = "nMu")
        self.out.branch("mu_charge",        "F",  lenVar = "nMu")
        self.out.branch("mu_tightId",       "I",  lenVar = "nMu")
        self.out.branch("mu_iso",           "F",  lenVar = "nMu")

        # jets
        self.out.branch("nJ",                       "I")
        self.out.branch("j_pt",                     "F",  lenVar = "nJ")
        self.out.branch("j_eta",                    "F",  lenVar = "nJ")
        self.out.branch("j_phi",                    "F",  lenVar = "nJ")
        self.out.branch("j_m",                      "F",  lenVar = "nJ")
        self.out.branch("j_puid",                   "I",  lenVar = "nJ")
        self.out.branch("j_jetid",                  "I",  lenVar = "nJ")
        self.out.branch("j_deepflavB",              "F",  lenVar = "nJ")
        self.out.branch("j_hadronFlavour",          "I",  lenVar = "nJ")


        # gen particles
        self.out.branch("nGenCand",              "I")
        self.out.branch("GenCand_id",            "I",  lenVar = "nGenCand")
        self.out.branch("GenCand_pt",            "F",  lenVar = "nGenCand")
        self.out.branch("GenCand_eta",           "F",  lenVar = "nGenCand")
        self.out.branch("GenCand_phi",           "F",  lenVar = "nGenCand")


    def endFile(self, inputFile, outputFile, inputTree, wrappedOutputTree):
        pass

    def selectGenParticles(self, event):

        event.selectedGenParticles = []
        genparticles = Collection(event, "GenPart")
        for genp in genparticles:
            event.selectedGenParticles.append(genp)

    def selectElectrons(self, event, elSel):

        event.selectedElectrons = []
        electrons = Collection(event, "Electron")
        for el in electrons:
            if not elSel.evalElectron(el): continue

            #check overlap with selected leptons 
            deltaR_to_leptons=[ el.p4().DeltaR(lep.p4()) for lep in event.selectedMuons ]
            hasLepOverlap=sum( [dR<0.4 for dR in deltaR_to_leptons] )
            if hasLepOverlap>0: continue

            setattr(el, 'id', 11)
            event.selectedElectrons.append(el)
            
        event.selectedElectrons.sort(key=lambda x: x.pt, reverse=True)

    def selectMuons(self, event, muSel):
        ## access a collection in nanoaod and create a new collection based on this

        event.selectedMuons = []
        muons = Collection(event, "Muon")
        for mu in muons:
            if not muSel.evalMuon(mu): continue
            setattr(mu, 'id', 13)
            event.selectedMuons.append(mu)

        event.selectedMuons.sort(key=lambda x: x.pt, reverse=True)

    def selectTaus(self, event, tauSel):

        event.selectedTaus = []
        taus = Collection(event, "Tau")
        for tau in taus:
            if not tauSel.evalTau(tau): continue

            #check overlap with selected leptons 
            deltaR_to_leptons=[ tau.p4().DeltaR(lep.p4()) for lep in event.selectedMuons+event.selectedElectrons ]
            hasLepOverlap=sum( [dR<0.4 for dR in deltaR_to_leptons] )
            if hasLepOverlap>0: continue

            setattr(tau, 'id', 15)
            event.selectedTaus.append(tau)

        event.selectedTaus.sort(key=lambda x: x.pt, reverse=True)

    def selectAK4Jets(self, event):
        ## Selected jets: pT>30, |eta|<4.7, pass tight ID

        event.selectedAK4Jets = []
        ak4jets = Collection(event, "Jet")
        for j in ak4jets:
            #if j.pt<30 :
            #    continue
            if abs(j.eta) > 2.5:
                continue

            #check overlap with selected leptons 
            deltaR_to_leptons=[ j.p4().DeltaR(lep.p4()) for lep in event.selectedMuons+event.selectedElectrons]
            hasLepOverlap=sum( [dR<0.4 for dR in deltaR_to_leptons] )
            if hasLepOverlap>0: continue

            event.selectedAK4Jets.append(j)

        event.selectedAK4Jets.sort(key=lambda x: x.pt, reverse=True)


    def selectTriggerObjects(self, event):
        event.selectedTriggerObjects = []
        triggerobjects = Collection(event, "TrigObj")
        for to in triggerobjects:
           if to.id!=11 and to.id!=13 and to.id!=15: continue
           event.selectedTriggerObjects.append(to)

    def analyze(self, event):
        """process event, return True (go to next module) or False (fail, go to next event)"""


	# Noise filters from JME
        if self.year=="2017" or self.year=="2018":
           if not (event.Flag_goodVertices and event.Flag_globalSuperTightHalo2016Filter and event.Flag_HBHENoiseFilter and event.Flag_HBHENoiseIsoFilter and event.Flag_EcalDeadCellTriggerPrimitiveFilter and event.Flag_BadPFMuonFilter and event.Flag_BadPFMuonDzFilter and event.Flag_hfNoisyHitsFilter and event.Flag_eeBadScFilter and event.Flag_ecalBadCalibFilter):
              return False

        if self.year=="2016" or self.year=="2016pre" or self.year=="2016post":
           if not (event.Flag_goodVertices and event.Flag_globalSuperTightHalo2016Filter and event.Flag_HBHENoiseFilter and event.Flag_HBHENoiseIsoFilter and event.Flag_EcalDeadCellTriggerPrimitiveFilter and event.Flag_BadPFMuonFilter and event.Flag_BadPFMuonDzFilter and event.Flag_hfNoisyHitsFilter and event.Flag_eeBadScFilter): #FIXME add noisy hit filter https://twiki.cern.ch/twiki/bin/view/CMS/MissingETOptionalFiltersRun2#UL_data
              return False

        
    #initiate object selector tools:
        elSel   = ElectronSelector()
        muSel   = MuonSelector()
        tauSel  = TauSelector()

        # apply object selection
        self.selectMuons(event, muSel)
        self.selectElectrons(event, elSel)
        self.selectTaus(event, tauSel)
        self.selectAK4Jets(event)

        if len(event.selectedMuons)<2: 
            return False

	# select gen particles in simulation
        if self.isMC:
            self.selectGenParticles(event)

    # apply preliminary loose lepton pt cuts based on trigger:
        

    ######################################################
    ###############  GEN-LEVEL ANALYSIS ##################
    ######################################################

        event.genCand=[]
        event.genIdx=[]
        if self.isMC:
            # skim gen particles 
            for genidx, genp in enumerate(event.selectedGenParticles):
                
                if (abs(genp.pdgId)==23 or abs(genp.pdgId)==22 or abs(genp.pdgId)==13):
                    event.genCand.append(genp)
                    event.genIdx.append(genidx)

            # high level gen particle variables
            gen_id          = [genp.pdgId for genp in event.genCand]
            gen_pt          = [genp.pt for genp in event.genCand]
            gen_eta         = [genp.eta for genp in event.genCand]
            gen_phi         = [genp.phi for genp in event.genCand]
            gen_Zmm_idx     = -1
            gen_Zmm_muidxs  = [(-1, -1)]
            for i, genp in enumerate(event.genCand):
                if abs(genp.pdgId)==23:
                    isMuplus, isMuminus = False, False
                    mu_pair = []
                    for j, d1 in enumerate(event.genCand):
                        #mu+ / mu-
                        if d1.pdgId==13 and d1.genPartIdxMother==event.genIdx[i] and not isMuplus:
                            isMuplus=True
                            mu_pair.append(j)
                        elif d1.pdgId==-13 and d1.genPartIdxMother==event.genIdx[i] and not isMuminus:
                            isMuminus=True
                            mu_pair.append(j)
                    if isMuplus and isMuminus:
                        gen_Zmm_idx = event.genIdx[i]
                        gen_Zmm_muidxs.append( (mu_pair[0], mu_pair[1]) )
                        #print("Z->mumu gen candidate found with idx ", gen_Zmm_idx, " mu1 ", gen_Zmm_muidxs[-1][0], " mu2 ", gen_Zmm_muidxs[-1][1]) 

                    

	# select jets and filter 
        jet_pt     = [jet.pt for jet in event.selectedAK4Jets]
        jet_eta    = [jet.eta for jet in event.selectedAK4Jets]
        jet_phi    = [jet.phi for jet in event.selectedAK4Jets]
        jet_m      = [jet.mass for jet in event.selectedAK4Jets]
        jet_deepflavB = [jet.btagDeepFlavB for jet in event.selectedAK4Jets]
        jet_puid      = [jet.puId for jet in event.selectedAK4Jets]
        jet_jetid      = [jet.jetId for jet in event.selectedAK4Jets]
        jet_hadronflavour = []
        for jet in event.selectedAK4Jets:
            if self.isMC:
                    jet_hadronflavour.append(jet.hadronFlavour)
            else:
                    jet_hadronflavour.append(-1)

	################################################
        ######### store branches #######################
	################################################

	# lepton branches
        self.out.fillBranch("nMu",               len(event.selectedMuons))
        self.out.fillBranch("mu_pt",             [muon.pt for muon in event.selectedMuons])
        self.out.fillBranch("mu_eta",            [muon.eta for muon in event.selectedMuons])
        self.out.fillBranch("mu_phi",            [muon.phi for muon in event.selectedMuons])
        self.out.fillBranch("mu_dxy",            [muon.dxy for muon in event.selectedMuons])
        self.out.fillBranch("mu_dz",             [muon.dz for muon in event.selectedMuons])
        self.out.fillBranch("mu_charge",         [muon.charge for muon in event.selectedMuons])
        self.out.fillBranch("mu_tightId",        [muon.tightId for muon in event.selectedMuons])
        self.out.fillBranch("mu_iso",            [muon.pfRelIso04_all for muon in event.selectedMuons])

	# jet branches
        self.out.fillBranch("nJ" ,             len(event.selectedAK4Jets))
        self.out.fillBranch("j_pt",            jet_pt)
        self.out.fillBranch("j_eta",           jet_eta)
        self.out.fillBranch("j_phi",           jet_phi)
        self.out.fillBranch("j_m",             jet_m)
        self.out.fillBranch("j_puid",          jet_puid)
        self.out.fillBranch("j_jetid",         jet_jetid)
        self.out.fillBranch("j_deepflavB",     jet_deepflavB)
        self.out.fillBranch("j_hadronFlavour", jet_hadronflavour)


        # GEN branches 
        if self.isMC:
            self.out.fillBranch("nGenCand",           len(event.genCand))
            self.out.fillBranch("GenCand_id" ,        gen_id)
            self.out.fillBranch("GenCand_pt" ,        gen_pt)
            self.out.fillBranch("GenCand_eta" ,       gen_eta)
            self.out.fillBranch("GenCand_phi" ,       gen_phi)

        return True


# define modules using the syntax 'name = lambda : constructor' to avoid having them loaded when not needed

analysis_mc2018     = lambda : Analysis(isMC=True, year="2018")
analysis_data2018   = lambda : Analysis(isMC=False, year="2018")

