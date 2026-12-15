// Configuracoes da extensao (compartilhadas entre o MakerWorld e a pagina de opcoes).

const KX_SETTING_DEFAULTS = {
  // Impressora de destino
  printerModel: 'Anycubic Kobra X',     // um dos modelos de KX_BRAND.models  
  nozzle: 'auto',                       // 'auto' = mesmo bico do projeto (0.25 / 0.4 / 0.6 / 0.8), senao 0.4

  // Perfil de processo
  printProfileMode: 'preserve',         // 'preserve' = altura de camada do autor | 'force'
  forcedLayerHeight: '0.20',
  keepAuthorSettings: true,             // aplica paredes, preenchimento, suporte... do autor

  // Filamentos
  padFilaments: false,                  // completa ate 4 filamentos (4 entradas do ACE)

  // Ajustes
  fixPlatePositions: true,              // reposiciona placas quando a mesa de origem e diferente
  forceExcludeObject: false,

  // Download do arquivo convertido (herdado da extensao do U1)
  downloadMethod: null,
  forceDownloadFilename: false,

  // Diagnostico
  debugReport: true,
  u1TestFault: 'none',
};

// Marca e modelos. "family" e a pasta de perfis em assets/kx (cada modelo foi
// gerado e conferido em separado no fatiador).
const KX_BRAND = {
  vendor: 'Anycubic',
  slicer: 'Anycubic Slicer Next',
  repo: 'makerworld-to-anycubic-kobra-x',
  defaultModel: 'Anycubic Kobra X',
  models: [
    { id: 'Anycubic Kobra X', label: 'Kobra X', bed: '260 × 260 mm', family: 'kobra-x' },
    { id: 'Anycubic Kobra 4', label: 'Kobra 4', bed: '260 × 260 mm', family: 'kobra-4' },
    { id: 'Anycubic Kobra S1', label: 'Kobra S1', bed: '250 × 250 mm', family: 'kobra-s1' },
    { id: 'Anycubic Kobra S1 Max', label: 'Kobra S1 Max', bed: '350 × 350 mm', family: 'kobra-s1-max' },
    { id: 'Anycubic Kobra 3', label: 'Kobra 3', bed: '255 × 255 mm', family: 'kobra-3' },
    { id: 'Anycubic Kobra 3 Max', label: 'Kobra 3 Max', bed: '426 × 420 mm', family: 'kobra-3-max' },
    { id: 'Anycubic Kobra 3 Max V2', label: 'Kobra 3 Max V2', bed: '426 × 420 mm', family: 'kobra-3-max-v2' },
  ],
};

function kxBrandModel(id) {
  return KX_BRAND.models.find(m => m.id === id) ||
    KX_BRAND.models.find(m => m.id === KX_BRAND.defaultModel);
}

if (typeof globalThis !== 'undefined') {
  globalThis.KX_BRAND = KX_BRAND;
  globalThis.kxBrandModel = kxBrandModel;
}
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { KX_SETTING_DEFAULTS, KX_BRAND, kxBrandModel };
}
