#!/usr/bin/env python3
"""Gera assets/kx/<modelo> a partir do Anycubic Slicer Next instalado.

    python3 tools/gerar_perfis.py --modelo "Anycubic Kobra X"      (um modelo)
    python3 tools/gerar_perfis.py --todos                          (todos os de kx_settings.js)

Em vez de ler os JSON de perfil direto (o fatiador ajusta varios valores ao
carregar: limites da maquina, padroes de preenchimento, ventoinhas...), o
script pede ao proprio Anycubic Slicer Next, pela linha de comando, para
gravar um projeto novo com cada combinacao de impressora + processo +
filamento. O que sai em assets/kx/<modelo> e exatamente o que o fatiador grava num
projeto sem nenhuma alteracao.

Rode de novo sempre que o Anycubic Slicer Next for atualizado.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

MODEL = 'Anycubic Kobra X'   # trocado por --modelo

# chaves de estado do projeto (o conversor monta; nao sao "perfil")
STATE_KEYS = {
    'different_settings_to_system', 'inherits_group', 'print_settings_id',
    'printer_settings_id', 'filament_settings_id', 'filament_colour',
    'filament_ids', 'name', 'from', 'version', 'print_compatible_printers',
    'filament_colour_info',
}

# O modo linha de comando grava algumas chaves que a interface nao grava, e
# deixa de gravar outras. Lista tirada da comparacao com projetos salvos pela
# interface do Anycubic Slicer Next 2.0.0.7 (3 e 4 filamentos).
CLI_ONLY = {
    'ace_t_box_vector', 'ace_t_nozzle_vector', 'ace_t_slot_vector', 'app_full_name',
    'app_version', 'compatible_machine_expression_group', 'compatible_printers_condition',
    'compatible_process_expression_group', 'filament_prime_volume', 'magic_doubles',
    'magic_numbers', 'magic_strings', 'project_name',
}
GUI_EXTRA = {
    'default_bed_type': '', 'fan_p3_speed': ['0'], 'fan_p4_speed': ['0'],
    'filament_timestamp': '', 'print_timestamp': '', 'printer_timestamp': '',
}
# listas que a interface grava com uma posicao por filamento, sempre iguais
UNIFORM_PER_FILAMENT = [
    'fan_p2_after_x_layers', 'fan_p2_before_x_layers', 'fan_p2_speed_before_x_layers',
    'fan_p3_speed', 'fan_p4_speed', 'fan_speed_after_x_layers',
    'fan_speed_before_x_layers', 'ironing_fan_speed',
]

CUBE = [(0, 0, 0), (20, 0, 0), (20, 20, 0), (0, 20, 0), (0, 0, 20), (20, 0, 20), (20, 20, 20), (0, 20, 20)]
FACES = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]


def find_install():
    exe = [
        '/Applications/AnycubicSlicerNext.app/Contents/MacOS/AnycubicSlicerNext',
        os.path.expandvars(r'%ProgramFiles%\AnycubicSlicerNext\AnycubicSlicerNext.exe'),
    ]
    prof = [
        '/Applications/AnycubicSlicerNext.app/Contents/Resources/profiles',
        os.path.expandvars(r'%ProgramFiles%\AnycubicSlicerNext\resources\profiles'),
    ]
    return next((e for e in exe if os.path.isfile(e)), exe[0]), next((p for p in prof if os.path.isdir(p)), prof[0])


def slug(name):
    return re.sub(r'[^A-Za-z0-9.+-]+', '_', name).strip('_') + '.json'


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


def first(v):
    return v[0] if isinstance(v, list) and v else v


class Slicer:
    def __init__(self, exe, work):
        self.exe, self.work, self.n = exe, work, 0
        self.stl = os.path.join(work, 'cubo.stl')
        with open(self.stl, 'w') as o:
            o.write('solid c\n')
            for face in FACES:
                o.write('facet normal 0 0 0\nouter loop\n')
                for i in face:
                    o.write('vertex %d %d %d\n' % CUBE[i])
                o.write('endloop\nendfacet\n')
            o.write('endsolid c\n')

    def project(self, machine, process, filaments):
        """Projeto novo gravado pelo fatiador com estes perfis."""
        self.n += 1
        out = os.path.join(self.work, f'p{self.n}.3mf')
        cmd = [self.exe, '--debug', '1', '--datadir', os.path.join(self.work, 'data'),
               '--load-settings', f'{machine};{process}',
               '--load-filaments', ';'.join(filaments),
               '--export-3mf', out, self.stl]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if not os.path.isfile(out):
            sys.exit(f'O fatiador nao gerou o projeto ({os.path.basename(process)}):\n{r.stdout[-800:]}{r.stderr[-800:]}')
        with zipfile.ZipFile(out) as z:
            settings = json.loads(z.read('Metadata/project_settings.config'))
            model = z.read('3D/3dmodel.model')[:2000].decode('utf-8', 'ignore')
            info = z.read('Metadata/slice_info.config').decode('utf-8', 'ignore')
        os.remove(out)
        return settings, model, info


def family_of(model):
    return re.sub(r'[^a-z0-9]+', '-', model.lower().replace('anycubic ', '')).strip('-')


def main():
    global MODEL
    exe, profiles = find_install()
    ap = argparse.ArgumentParser()
    ap.add_argument('--fatiador', default=exe)
    ap.add_argument('--perfis', default=profiles)
    ap.add_argument('--modelo', default=MODEL)
    ap.add_argument('--todos', action='store_true')
    ap.add_argument('--saida')
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    if args.todos:
        text = open(os.path.join(here, '..', 'kx_settings.js'), encoding='utf-8').read()
        for model in re.findall(r"\{ id: '([^']+)'", text):
            subprocess.run([sys.executable, os.path.abspath(__file__), '--modelo', model], check=True)
        return
    MODEL = args.modelo
    if not args.saida:
        args.saida = os.path.join(here, '..', 'assets', 'kx', family_of(MODEL))

    vendor = os.path.join(args.perfis, 'Anycubic')
    vendor_index = load(os.path.join(args.perfis, 'Anycubic.json'))
    out = os.path.abspath(args.saida)
    work = tempfile.mkdtemp(prefix='kx-perfis-')
    slicer = Slicer(args.fatiador, work)

    def profiles_of(kind):
        res = []
        for name in sorted(os.listdir(os.path.join(vendor, kind))):
            if not name.endswith('.json'):
                continue
            path = os.path.join(vendor, kind, name)
            if kind == 'machine':
                if not re.fullmatch(re.escape(MODEL) + r' [0-9.]+ nozzle\.json', name):
                    continue
            elif f'@{MODEL} ' not in name:
                continue
            res.append((path, load(path)))
        return res

    raw_machines = profiles_of('machine')
    raw_processes = profiles_of('process')
    raw_filaments = profiles_of('filament')
    if not raw_machines:
        sys.exit(f'Nenhum perfil da {MODEL} em {vendor}')

    def path_of(items, name):
        return next(p for p, d in items if d['name'] == name)

    machine_profile_keys = set()
    for _, d in raw_machines:
        machine_profile_keys |= set(d)

    # ---- quais listas tem uma posicao por filamento
    m0_path, m0 = next((p, d) for p, d in raw_machines if first(d.get('nozzle_diameter')) == '0.4')
    p0 = path_of(raw_processes, m0['default_print_profile'])
    compat0 = [p for p, d in raw_filaments if m0['name'] in d.get('compatible_printers', [])]
    one, model_xml, slice_info = slicer.project(m0_path, p0, compat0[:1])
    three, _, _ = slicer.project(m0_path, p0, compat0[:3])
    per_filament = sorted(
        k for k in one
        if k not in STATE_KEYS and k not in CLI_ONLY and isinstance(one[k], list) and isinstance(three.get(k), list)
        and len(one[k]) == 1 and len(three[k]) == 3)
    per_filament_set = set(per_filament)

    machines, processes, filaments = [], [], []
    machine_keys, process_keys = set(), set()
    if os.path.isdir(out):
        shutil.rmtree(out)

    for m_path, m in raw_machines:
        name = m['name']
        nozzle = str(first(m.get('nozzle_diameter')))
        # O perfil de 0.8 da Kobra 4 aponta, por engano do fatiador, para os
        # padroes da Kobra X; aqui valem os equivalentes da propria maquina.
        def own(default):
            return re.sub(r'@Anycubic Kobra [^ ]+(?: [A-Za-z][^ ]*)* (?=[0-9.]+ nozzle$)', f'@{MODEL} ', str(default))
        default_process = own(m.get('default_print_profile'))
        default_filament = own(first(m.get('default_filament_profile')))
        m_filaments = [(p, d) for p, d in raw_filaments if name in d.get('compatible_printers', [])]
        m_processes = [(p, d) for p, d in raw_processes if name in d.get('compatible_printers', [])]
        # alguns perfis de fabrica apontam para um processo padrao que nao existe
        # (Kobra S1 0.6 e 0.8): vale o "Standard" de camada mais alta da maquina
        if default_process not in [d['name'] for _, d in m_processes]:
            std = sorted((d['name'] for _, d in m_processes if ' Standard @' in d['name']),
                         key=lambda n: float(n.split('mm')[0]))
            default_process = (std or [m_processes[0][1]['name']])[-1]
            print('processo padrao corrigido:', name, '->', default_process)
        f_default = path_of(m_filaments, default_filament)

        # filamentos: um projeto com todos de uma vez
        s, _, _ = slicer.project(m_path, path_of(m_processes, default_process), [p for p, _ in m_filaments])
        for i, (_, d) in enumerate(m_filaments):
            flat = {}
            for k in per_filament:
                v = s.get(k)
                if isinstance(v, list) and len(v) == 1 and len(m_filaments) > 1:
                    v = v * len(m_filaments)      # o fatiador gravou um valor so para todos
                if not isinstance(v, list) or len(v) != len(m_filaments):
                    sys.exit(f'Lista por filamento com tamanho inesperado: {k} ({name}: {len(v) if isinstance(v, list) else v} x {len(m_filaments)})')
                flat[k] = v[i]
            if s['filament_settings_id'][i] != d['name']:
                sys.exit(f"Ordem de filamentos inesperada: {s['filament_settings_id'][i]} != {d['name']}")
            rel = 'filament/' + slug(d['name'])
            dump(os.path.join(out, rel), flat)
            filaments.append({
                'name': d['name'], 'base': d['name'].split(' @')[0],
                'type': str(flat.get('filament_type', '')),
                'vendor': str(flat.get('filament_vendor', '')),
                'filamentId': s['filament_ids'][i],
                'compatiblePrinters': [name], 'file': rel,
            })

        # processos (e a maquina, tirada do projeto com o processo padrao)
        for p_path, d in m_processes:
            s, _, _ = slicer.project(m_path, p_path, [f_default])
            mk = {k for k in s if k in machine_profile_keys and k not in STATE_KEYS
                  and k not in per_filament_set and k not in CLI_ONLY}
            flat = {k: v for k, v in s.items()
                    if k not in mk and k not in STATE_KEYS and k not in per_filament_set and k not in CLI_ONLY}
            for k, v in GUI_EXTRA.items():
                flat.setdefault(k, v)
            process_keys |= set(flat)
            rel = 'process/' + slug(d['name'])
            dump(os.path.join(out, rel), flat)
            processes.append({
                'name': d['name'], 'layerHeight': str(s.get('layer_height')),
                'standard': ' Standard @' in d['name'],
                'compatiblePrinters': s.get('print_compatible_printers') or [name], 'file': rel,
            })
            if d['name'] == default_process:
                machine_keys |= mk
                rel_m = 'machine/' + slug(name)
                dump(os.path.join(out, rel_m), {k: s[k] for k in s if k in mk})
                machines.append({
                    'name': name, 'model': MODEL, 'nozzle': nozzle, 'file': rel_m,
                    'printableArea': s.get('printable_area'),
                    'printableHeight': s.get('printable_height'),
                    'defaultProcess': default_process,
                    'defaultFilament': default_filament,
                    'defaultBedType': s.get('curr_bed_type'),
                })

    app = (re.search(r'name="Application">([^<]*)', model_xml) or [None, ''])[1]
    client = (re.search(r'Client-Version" value="([^"]*)"', slice_info) or [None, ''])[1]
    index = {
        'generatedFrom': {
            'slicer': 'Anycubic Slicer Next',
            'profilesVersion': vendor_index.get('version'),
            'application': app,
            'projectVersion': one.get('version'),
            'clientVersion': client,
        },
        'machines': machines,
        'processes': processes,
        'filaments': filaments,
        'keys': {
            'machine': sorted(machine_keys),
            'process': sorted(process_keys - machine_keys),
            'filament': per_filament,
            'uniformPerFilament': UNIFORM_PER_FILAMENT,
            'projectOrder': sorted(set(one.keys()) - CLI_ONLY | set(GUI_EXTRA) | STATE_KEYS),
        },
    }
    dump(os.path.join(out, 'index.json'), index)
    shutil.rmtree(work, ignore_errors=True)

    print(index['generatedFrom'])
    print(f"maquinas {len(machines)} | processos {len(processes)} | filamentos {len(filaments)} | projetos gerados {slicer.n}")
    print(f"chaves: maquina {len(machine_keys)}, processo {len(process_keys - machine_keys)}, por filamento {len(per_filament)}")


if __name__ == '__main__':
    main()
