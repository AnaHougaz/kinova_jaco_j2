#!/usr/bin/env python3
"""Gera o mundo Gazebo (.world) e o YAML da planning scene a partir de lab_layout.yaml."""

import argparse
import os
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

import yaml


def carregar_layout(caminho_yaml: str) -> dict:
    """Lê e valida os campos obrigatórios de lab_layout.yaml."""
    with open(caminho_yaml, "r", encoding="utf-8") as arquivo:
        dados = yaml.safe_load(arquivo)

    if not isinstance(dados, dict) or "obstaculos" not in dados:
        raise ValueError("lab_layout.yaml inválido: chave 'obstaculos' ausente.")

    for obs in dados["obstaculos"]:
        for campo in ("id", "tipo", "posicao", "orientacao_rpy", "dimensoes"):
            if campo not in obs:
                raise ValueError(f"Obstáculo sem campo obrigatório '{campo}': {obs}")
        if obs["tipo"] != "box":
            raise ValueError(f"Tipo não suportado '{obs['tipo']}' em '{obs['id']}'. Use 'box'.")
        if len(obs["posicao"]) != 3 or len(obs["orientacao_rpy"]) != 3 or len(obs["dimensoes"]) != 3:
            raise ValueError(f"Vetores de pose/dimensão devem ter tamanho 3 em '{obs['id']}'.")

    return dados


def construir_sdf(layout: dict) -> str:
    """Constrói o conteúdo XML/SDF do mundo Gazebo a partir do layout."""
    sdf = ET.Element("sdf", version="1.6")
    world = ET.SubElement(sdf, "world", name="jaco_lab")

    # Iluminação e plano de solo padrão
    inc_sun = ET.SubElement(world, "include")
    ET.SubElement(inc_sun, "uri").text = "model://sun"

    inc_ground = ET.SubElement(world, "include")
    ET.SubElement(inc_ground, "uri").text = "model://ground_plane"

    for obs in layout["obstaculos"]:
        model = ET.SubElement(world, "model", name=str(obs["id"]))
        ET.SubElement(model, "static").text = "true"

        x, y, z = obs["posicao"]
        r, p, yaw = obs["orientacao_rpy"]
        dx, dy, dz = obs["dimensoes"]
        rgba = obs.get("cor_rgba", [0.6, 0.6, 0.6, 1.0])

        ET.SubElement(model, "pose").text = f"{x} {y} {z} {r} {p} {yaw}"
        link = ET.SubElement(model, "link", name="link")

        # Colisão
        collision = ET.SubElement(link, "collision", name="collision")
        geom_c = ET.SubElement(collision, "geometry")
        box_c = ET.SubElement(geom_c, "box")
        ET.SubElement(box_c, "size").text = f"{dx} {dy} {dz}"

        # Visual
        visual = ET.SubElement(link, "visual", name="visual")
        geom_v = ET.SubElement(visual, "geometry")
        box_v = ET.SubElement(geom_v, "box")
        ET.SubElement(box_v, "size").text = f"{dx} {dy} {dz}"

        material = ET.SubElement(visual, "material")
        cor_str = " ".join(str(c) for c in rgba)
        ET.SubElement(material, "ambient").text = cor_str
        ET.SubElement(material, "diffuse").text = cor_str

    xml_bruto = ET.tostring(sdf, encoding="utf-8")
    return minidom.parseString(xml_bruto).toprettyxml(indent="  ")


def construir_planning_scene_yaml(layout: dict) -> dict:
    """Gera dicionário da planning scene preservando o mesmo layout de lab_layout.yaml."""
    margem = float(layout.get("margem_seguranca_planning_scene", 0.0))
    obstaculos_saida = []

    for obs in layout["obstaculos"]:
        dx, dy, dz = obs["dimensoes"]
        obstaculos_saida.append(
            {
                "id": str(obs["id"]),
                "tipo": str(obs["tipo"]),
                "posicao": [float(v) for v in obs["posicao"]],
                "orientacao_rpy": [float(v) for v in obs["orientacao_rpy"]],
                "dimensoes": [
                    round(float(dx) + 2.0 * margem, 6),
                    round(float(dy) + 2.0 * margem, 6),
                    round(float(dz) + 2.0 * margem, 6),
                ],
            }
        )

    return {
        "frame_referencia": layout.get("frame_referencia", "world"),
        "margem_seguranca_aplicada": margem,
        "obstaculos": obstaculos_saida,
    }


def gerar_arquivos(caminho_layout: str, caminho_world: str, caminho_scene: str) -> None:
    """Executa a geração completa dos dois artefatos de cena."""
    layout = carregar_layout(caminho_layout)

    os.makedirs(os.path.dirname(os.path.abspath(caminho_world)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(caminho_scene)), exist_ok=True)

    sdf_texto = construir_sdf(layout)
    with open(caminho_world, "w", encoding="utf-8") as arq_world:
        arq_world.write(sdf_texto)

    scene_dict = construir_planning_scene_yaml(layout)
    with open(caminho_scene, "w", encoding="utf-8") as arq_scene:
        yaml.safe_dump(scene_dict, arq_scene, sort_keys=False, allow_unicode=True)


def main() -> int:
    raiz_padrao = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    parser = argparse.ArgumentParser(
        description="Gera jaco_lab.world e planning_scene_lab.yaml a partir de lab_layout.yaml."
    )
    parser.add_argument(
        "--layout",
        default=os.path.join(raiz_padrao, "lab_layout.yaml"),
        help="Caminho para lab_layout.yaml",
    )
    parser.add_argument(
        "--world",
        default=os.path.join(raiz_padrao, "jaco_sim", "worlds", "jaco_lab.world"),
        help="Caminho de saída para jaco_lab.world",
    )
    parser.add_argument(
        "--scene",
        default=os.path.join(raiz_padrao, "jaco_sim", "config", "planning_scene_lab.yaml"),
        help="Caminho de saída para planning_scene_lab.yaml",
    )
    args = parser.parse_args()

    gerar_arquivos(args.layout, args.world, args.scene)
    print(f"[OK] Mundo Gazebo gerado em: {args.world}")
    print(f"[OK] Planning scene gerada em: {args.scene}")
    return 0


if __name__ == "__main__":
    sys.exit(main())