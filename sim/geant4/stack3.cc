// stack3: cosmic muons through three aligned sPHENIX inner-HCal tiles (no optical photons: energy deposit per tile only).
// Usage: stack3 hull.txt pitch_mm roof_cm nEvents seed out.csv     hull.txt: one "x y" (mm) per line, tile outline
// Flux: Reyna (hep-ph/0604145) I(p,th) = cos^3(th) I_V(p cos th), I_V flat below 1 GeV/c [EST], p 0.2-1000 GeV/c.
// Each event is a muon through a point of the middle tile's plane (box + 20 mm), drawn from that flux, started above the roof.
// STACK_TRACKS=file (env): also writes every step of every track (event,track,parent,pdg,p_MeV,x,y,z), for pictures.
// The run prints the live time the events stand for, so counts turn into rates per minute.
#include "G4RunManagerFactory.hh"
#include "G4VUserDetectorConstruction.hh"
#include "G4VUserPrimaryGeneratorAction.hh"
#include "G4UserEventAction.hh"
#include "G4UserSteppingAction.hh"
#include "G4VUserActionInitialization.hh"
#include "FTFP_BERT.hh"
#include "G4NistManager.hh"
#include "G4Box.hh"
#include "G4ExtrudedSolid.hh"
#include "G4LogicalVolume.hh"
#include "G4PVPlacement.hh"
#include "G4ParticleGun.hh"
#include "G4ParticleTable.hh"
#include "G4Event.hh"
#include "G4Step.hh"
#include "G4StepPoint.hh"
#include "G4Track.hh"
#include "G4UImanager.hh"
#include "G4SystemOfUnits.hh"
#include "Randomize.hh"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <vector>

static std::vector<G4TwoVector> hull; static double pitch, roofCm; static double bx0 = 1e9, bx1 = -1e9, by0 = 1e9, by1 = -1e9;
static double edep[3]; static std::ofstream out, trk; static int evt;
static const double T = 7.0, ZR = 600.0;   // tile thickness, height of the roof's underside above the middle tile (mm)

struct Det : G4VUserDetectorConstruction {
  G4VPhysicalVolume* Construct() override {
    auto* n = G4NistManager::Instance();
    auto* air = n->FindOrBuildMaterial("G4_AIR"); auto* ps = n->FindOrBuildMaterial("G4_POLYSTYRENE");
    auto* con = n->FindOrBuildMaterial("G4_CONCRETE"); auto* abs_ = n->FindOrBuildMaterial("G4_POLYACRYLONITRILE");
    auto* w = new G4LogicalVolume(new G4Box("w", 6 * m, 6 * m, 3 * m), air, "w");
    auto* pw = new G4PVPlacement(nullptr, {}, w, "w", nullptr, false, 0);
    if (roofCm > 0) new G4PVPlacement(nullptr, {0, 0, (ZR + roofCm * 5) * mm}, new G4LogicalVolume(new G4Box("roof", 5.9 * m, 5.9 * m, roofCm * 5 * mm), con, "roof"), "roof", w, false, 0);
    auto* tl = new G4LogicalVolume(new G4ExtrudedSolid("tile", hull, T / 2 * mm, {0, 0}, 1, {0, 0}, 1), ps, "tile");
    for (int i = 0; i < 3; i++) new G4PVPlacement(nullptr, {0, 0, (1 - i) * pitch * mm}, tl, "tile", w, false, i);
    // printed case lid and floor, 2.4 mm each
    auto* lid = new G4LogicalVolume(new G4Box("lid", (bx1 - bx0) / 2 + 10, (by1 - by0) / 2 + 10, 1.2), abs_, "lid");
    for (int s : {-1, 1}) new G4PVPlacement(nullptr, {(bx0 + bx1) / 2, (by0 + by1) / 2, s * (pitch + 20.0)}, lid, "lid", w, false, 0);
    return pw;
  }
};
static double IV(double p) { if (p < 1) p = 1; double y = std::log10(p); return 0.00253 * std::pow(p, -(0.2455 + 1.288 * y - 0.2555 * y * y + 0.0209 * y * y * y)); } // 1/(cm2 s sr GeV)
struct Flux {   // table of dN/(dA dt dcos dlnp) = 2 pi cos th * cos^3 th I_V(p cos th) * p
  std::vector<double> cdf; double total = 0; static const int NC = 200, NP = 300;
  Flux() { for (int i = 0; i < NC; i++) for (int j = 0; j < NP; j++) { double c = 0.05 + 0.95 * (i + .5) / NC, p = 0.2 * std::pow(5000., (j + .5) / NP);
      total += 2 * M_PI * std::pow(c, 4) * IV(p * c) * p * (0.95 / NC) * (std::log(5000.) / NP); cdf.push_back(total); } }
  void draw(double& c, double& p) { int k = std::lower_bound(cdf.begin(), cdf.end(), G4UniformRand() * total) - cdf.begin();
    c = 0.05 + 0.95 * (k / NP + G4UniformRand()) / NC; p = 0.2 * std::pow(5000., (k % NP + G4UniformRand()) / NP); }
};
static Flux* flux;
struct Gen : G4VUserPrimaryGeneratorAction {
  G4ParticleGun g{1};
  void GeneratePrimaries(G4Event* e) override {
    double c, p; flux->draw(c, p); double s = std::sqrt(1 - c * c), f = 2 * M_PI * G4UniformRand();
    G4ThreeVector d(s * std::cos(f), s * std::sin(f), -c), x(bx0 - 20 + (bx1 - bx0 + 40) * G4UniformRand(), by0 - 20 + (by1 - by0 + 40) * G4UniformRand(), 0);
    double h = ZR + roofCm * 10 + 10; if (roofCm <= 0) h = pitch + 60;
    double L = std::min(h / c, 5500.0); // very flat tracks start inside the hall
    g.SetParticleDefinition(G4ParticleTable::GetParticleTable()->FindParticle(G4UniformRand() < 0.56 ? "mu+" : "mu-"));
    g.SetParticlePosition(x - d * L); g.SetParticleMomentumDirection(d); double M = 0.10566; g.SetParticleEnergy((std::sqrt(p * p + M * M) - M) * GeV);
    g.GeneratePrimaryVertex(e);
  }
};
struct Ev : G4UserEventAction {
  void BeginOfEventAction(const G4Event* e) override { evt = e->GetEventID(); edep[0] = edep[1] = edep[2] = 0; }
  void EndOfEventAction(const G4Event*) override { if (edep[0] + edep[1] + edep[2] > 0) out << edep[0] / MeV << "," << edep[1] / MeV << "," << edep[2] / MeV << "\n"; }
};
struct St : G4UserSteppingAction {
  void UserSteppingAction(const G4Step* s) override {
    if (trk.is_open()) { auto* t = s->GetTrack(); auto w = [&](const G4StepPoint* q) { auto x = q->GetPosition(); trk << evt << "," << t->GetTrackID() << "," << t->GetParentID() << "," << t->GetDefinition()->GetPDGEncoding() << "," << q->GetMomentum().mag() / MeV << "," << x.x() << "," << x.y() << "," << x.z() << "\n"; };
      if (t->GetCurrentStepNumber() == 1) w(s->GetPreStepPoint()); w(s->GetPostStepPoint()); }
    double e = s->GetTotalEnergyDeposit(); if (e <= 0) return;
    auto* v = s->GetPreStepPoint()->GetPhysicalVolume(); if (v && v->GetName() == "tile" && s->GetPreStepPoint()->GetGlobalTime() < 1000 * ns + s->GetTrack()->GetVertexPosition().mag() / 299. * ns) edep[v->GetCopyNo()] += e; }
};
struct Act : G4VUserActionInitialization { void Build() const override { SetUserAction(new Gen); SetUserAction(new Ev); SetUserAction(new St); } };

int main(int, char** a) {
  std::ifstream f(a[1]); double x, y; while (f >> x >> y) { hull.push_back({x, y}); bx0 = std::min(bx0, x); bx1 = std::max(bx1, x); by0 = std::min(by0, y); by1 = std::max(by1, y); }
  pitch = atof(a[2]); roofCm = atof(a[3]); long n = atol(a[4]); G4Random::setTheSeed(atol(a[5])); out.open(a[6]); if (getenv("STACK_TRACKS")) trk.open(getenv("STACK_TRACKS"));
  flux = new Flux; double A = (bx1 - bx0 + 40) * (by1 - by0 + 40) / 100;
  out << "# live_min " << n / (flux->total * A * 60) << " flux_per_cm2_min " << flux->total * 60 << "\n";
  auto* r = G4RunManagerFactory::CreateRunManager(G4RunManagerType::Serial);
  r->SetUserInitialization(new Det); r->SetUserInitialization(new FTFP_BERT(0)); r->SetUserInitialization(new Act);
  G4UImanager::GetUIpointer()->ApplyCommand("/process/had/verbose 0"); r->Initialize(); r->BeamOn(n); delete r;
}
