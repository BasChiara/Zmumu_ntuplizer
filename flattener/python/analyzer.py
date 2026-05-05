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
        self.out.branch("mu1_pt",            "F")
        self.out.branch("mu1_eta",           "F")
        self.out.branch("mu1_phi",           "F")
        self.out.branch("mu1_dxy",           "F")
        self.out.branch("mu1_dz",            "F")
        self.out.branch("mu1_charge",        "F")
        self.out.branch("mu1_tightId",       "I")
        self.out.branch("mu1_iso",           "F")
        self.out.branch("mu2_pt",            "F")
        self.out.branch("mu2_eta",           "F")
        self.out.branch("mu2_phi",           "F")
        self.out.branch("mu2_dxy",           "F")
        self.out.branch("mu2_dz",            "F")
        self.out.branch("mu2_charge",        "F")
        self.out.branch("mu2_tightId",       "I")
        self.out.branch("mu2_iso",           "F")

        # jets
        self.out.branch("nj",               "I")
        self.out.branch("j_pt",             "F",  lenVar = "nj")
        self.out.branch("j_eta",            "F",  lenVar = "nj")
        self.out.branch("j_phi",            "F",  lenVar = "nj")
        self.out.branch("j_m",              "F",  lenVar = "nj")
        self.out.branch("j_puid",           "I",  lenVar = "nj")
        self.out.branch("j_jetid",          "I",  lenVar = "nj")
        self.out.branch("j_ParTRawB",       "F",  lenVar = "nj")
        self.out.branch("j_ParTRawC",       "F",  lenVar = "nj")
        self.out.branch("j_ParTRawOther",         "F",  lenVar = "nj")
        self.out.branch("j_ParTRawSingletau",         "F",  lenVar = "nj")
        self.out.branch("j_ParTRawTauhtaue",         "F",  lenVar = "nj")
        self.out.branch("j_ParTRawTauhtauh",         "F",  lenVar = "nj")
        self.out.branch("j_ParTRawTauhtaumu",         "F",  lenVar = "nj")
        self.out.branch("j_deepflavB", "F",  lenVar = "nj")
        self.out.branch("j_hadronFlavour", "I",  lenVar = "nj")

        # Z->mumu
        self.out.branch("mumu_pt",              "F")
        self.out.branch("mumu_eta",             "F")
        self.out.branch("mumu_phi",             "F")
        self.out.branch("mumu_charge",          "F")
        self.out.branch("mumu_mass",            "F")
        self.out.branch("mumu_dz",              "F")


        # gen particles
        self.out.branch("nGenCand",              "I")
        self.out.branch("GenCand_id",            "I",  lenVar = "nGenCand")
        self.out.branch("GenCand_pt",            "F",  lenVar = "nGenCand")
        self.out.branch("GenCand_eta",           "F",  lenVar = "nGenCand")
        self.out.branch("GenCand_phi",           "F",  lenVar = "nGenCand")
        self.out.branch("Gen_Z_idx",             "I")
        self.out.branch("Gen_Z_mu1_idx",         "I")
        self.out.branch("Gen_Z_mu2_idx",         "I")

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

        # combine OS muons
        if len(event.selectedMuons)<2: return False
        MuMu_pairs = []
        MuMu_dz = []
        MuMu_idxs = []
        for i1, mu1 in enumerate(event.selectedMuons):
            for i2, mu2 in enumerate(event.selectedMuons):
                if i2<=i1: continue
                if mu1.charge*mu2.charge>0: continue

                MuMu_pairs.append( mu1.p4() + mu2.p4() )
                MuMu_dz.append( abs(mu1.dz - mu2.dz) )
                MuMu_idxs.append( (i1, i2) )
        if len(MuMu_pairs)==0: return False
        # keep only the pair with smallest dz
        best_idx = MuMu_dz.index(min(MuMu_dz))
        event.selectedMuons = [ event.selectedMuons[MuMu_idxs[best_idx][0]], event.selectedMuons[MuMu_idxs[best_idx][1]] ]
        MuMu_p4 = MuMu_pairs[best_idx]
        MuMu_dz = MuMu_dz[best_idx]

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
                #print(" ", genidx," pdgID ", genp.pdgId, " status ", genp.status, "motherID", event.selectedGenParticles[genp.genPartIdxMother].pdgId if genp.genPartIdxMother>=0 else "None")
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
        self.out.fillBranch("mu1_pt",             event.selectedMuons[0].pt)
        self.out.fillBranch("mu1_eta",            event.selectedMuons[0].eta)
        self.out.fillBranch("mu1_phi",            event.selectedMuons[0].phi)
        self.out.fillBranch("mu1_dxy",            event.selectedMuons[0].dxy)
        self.out.fillBranch("mu1_dz",             event.selectedMuons[0].dz)
        self.out.fillBranch("mu1_charge",         event.selectedMuons[0].charge)
        self.out.fillBranch("mu1_tightId",        event.selectedMuons[0].tightId)
        self.out.fillBranch("mu1_iso",            event.selectedMuons[0].pfRelIso04_all)

        self.out.fillBranch("mu2_pt",             event.selectedMuons[1].pt)
        self.out.fillBranch("mu2_eta",            event.selectedMuons[1].eta)
        self.out.fillBranch("mu2_phi",            event.selectedMuons[1].phi)
        self.out.fillBranch("mu2_dxy",            event.selectedMuons[1].dxy)
        self.out.fillBranch("mu2_dz",             event.selectedMuons[1].dz)
        self.out.fillBranch("mu2_charge",         event.selectedMuons[1].charge)
        self.out.fillBranch("mu2_tightId",        event.selectedMuons[1].tightId)
        self.out.fillBranch("mu2_iso",            event.selectedMuons[1].pfRelIso04_all)

    # mumu branches
        self.out.fillBranch("mumu_pt",            MuMu_p4.Pt())
        self.out.fillBranch("mumu_eta",           MuMu_p4.Eta())
        self.out.fillBranch("mumu_phi",           MuMu_p4.Phi())
        self.out.fillBranch("mumu_charge",        event.selectedMuons[0].charge + event.selectedMuons[1].charge)
        self.out.fillBranch("mumu_mass",          MuMu_p4.M())
        self.out.fillBranch("mumu_dz",            MuMu_dz)

	# jet branches
        self.out.fillBranch("nj" ,             len(event.selectedAK4Jets))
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
            self.out.fillBranch("Gen_Z_idx",          gen_Zmm_idx)
            self.out.fillBranch("Gen_Z_mu1_idx",      gen_Zmm_muidxs[-1][0]) #FIXME tremendo
            self.out.fillBranch("Gen_Z_mu2_idx",      gen_Zmm_muidxs[-1][1])

        return True


# define modules using the syntax 'name = lambda : constructor' to avoid having them loaded when not needed

analysis_mc2018     = lambda : Analysis(isMC=True, year="2018")
analysis_data2018   = lambda : Analysis(isMC=False, year="2018")

