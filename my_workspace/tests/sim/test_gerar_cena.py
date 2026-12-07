"""Testes unitários para verificar consistência entre lab_layout.yaml, .world e planning_scene_lab.yaml."""

import os
import sys
import xml.etree.ElementTree as ET

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "jaco_sim", "scripts"))

import gerar_cena  # noqa: E402


def test_gerar_cena_consistencia_world_e_planning_scene(tmp_path):
    caminho_layout = os.path.join(RAIZ, "lab_layout.yaml")
    caminho_world = tmp_path / "jaco_lab.world"
    caminho_scene = tmp_path / "planning_scene_lab.yaml"

    gerar_cena.gerar_arquivos(caminho_layout, str(caminho_world), str(caminho_scene))

    assert caminho_world.exists()
    assert caminho_scene.exists()

    with open(caminho_layout, "r", encoding="utf-8") as arq:
        layout = yaml.safe_load(arq)
    with open(caminho_scene, "r", encoding="utf-8") as arq:
        scene = yaml.safe_load(arq)

    arvore = ET.parse(caminho_world)
    raiz_sdf = arvore.getroot()
    modelos_world = {m.attrib["name"]: m for m in raiz_sdf.findall("./world/model")}

    ids_layout = [o["id"] for o in layout["obstaculos"]]
    ids_scene = [o["id"] for o in scene["obstaculos"]]

    assert ids_scene == ids_layout
    assert set(modelos_world.keys()) == set(ids_layout)

    margem = float(layout.get("margem_seguranca_planning_scene", 0.0))
    for obs_layout, obs_scene in zip(layout["obstaculos"], scene["obstaculos"]):
        assert obs_scene["posicao"] == obs_layout["posicao"]
        assert obs_scene["orientacao_rpy"] == obs_layout["orientacao_rpy"]
        for d_l, d_s in zip(obs_layout["dimensoes"], obs_scene["dimensoes"]):
            assert abs(d_s - (d_l + 2.0 * margem)) < 1e-6

        modelo = modelos_world[obs_layout["id"]]
        pose_txt = modelo.find("pose").text.split()
        pose_vals = [float(v) for v in pose_txt]
        assert pose_vals[:3] == obs_layout["posicao"]
        assert pose_vals[3:] == obs_layout["orientacao_rpy"]

        size_txt = modelo.find("./link/collision/geometry/box/size").text.split()
        size_vals = [float(v) for v in size_txt]
        assert size_vals == obs_layout["dimensoes"]