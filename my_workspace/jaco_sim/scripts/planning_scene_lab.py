#!/usr/bin/env python3
"""Publica os obstáculos do laboratório na planning scene do MoveIt."""

import argparse
import os
import sys

import moveit_commander
import rospy
import yaml
from geometry_msgs.msg import PoseStamped
from tf.transformations import quaternion_from_euler


def carregar_cena(caminho_yaml: str) -> dict:
    with open(caminho_yaml, "r", encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)


def aguardar_objeto(scene: moveit_commander.PlanningSceneInterface, nome: str, presente: bool, timeout: float = 5.0) -> bool:
    """Aguarda confirmação do MoveIt de que o objeto foi adicionado ou removido."""
    inicio = rospy.get_time()
    while (rospy.get_time() - inicio) < timeout and not rospy.is_shutdown():
        conhecidos = scene.get_known_object_names()
        if (nome in conhecidos) == presente:
            return True
        rospy.sleep(0.1)
    return False


def publicar_obstaculos(scene: moveit_commander.PlanningSceneInterface, dados_cena: dict) -> bool:
    frame = dados_cena.get("frame_referencia", "world")
    todos_ok = True

    for obs in dados_cena["obstaculos"]:
        nome = obs["id"]
        pose = PoseStamped()
        pose.header.frame_id = frame
        pose.header.stamp = rospy.Time.now()

        x, y, z = obs["posicao"]
        r, p, yaw = obs["orientacao_rpy"]
        qx, qy, qz, qw = quaternion_from_euler(r, p, yaw)

        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.position.z = float(z)
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        dx, dy, dz = obs["dimensoes"]
        scene.add_box(nome, pose, size=(float(dx), float(dy), float(dz)))

        if aguardar_objeto(scene, nome, presente=True):
            rospy.loginfo("[planning_scene_lab] Obstáculo adicionado: %s", nome)
        else:
            rospy.logerr("[planning_scene_lab] Falha ao confirmar obstáculo: %s", nome)
            todos_ok = False

    return todos_ok


def limpar_obstaculos(scene: moveit_commander.PlanningSceneInterface, dados_cena: dict) -> None:
    for obs in dados_cena["obstaculos"]:
        nome = obs["id"]
        scene.remove_world_object(nome)
        aguardar_objeto(scene, nome, presente=False)
        rospy.loginfo("[planning_scene_lab] Obstáculo removido: %s", nome)


def main() -> int:
    raiz_padrao = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cena_padrao = os.path.join(raiz_padrao, "jaco_sim", "config", "planning_scene_lab.yaml")

    parser = argparse.ArgumentParser(description="Publica obstáculos do laboratório na planning scene do MoveIt.")
    parser.add_argument("--scene", default=cena_padrao, help="Caminho para planning_scene_lab.yaml")
    parser.add_argument("--limpar", action="store_true", help="Remove os obstáculos da planning scene e encerra.")
    parser.add_argument("--manter", action="store_true", help="Mantém o nó ativo após publicar.")
    args, _ = parser.parse_known_args()

    moveit_commander.roscpp_initialize(sys.argv)
    rospy.init_node("planning_scene_lab", anonymous=True)

    caminho_scene = rospy.get_param("~scene_yaml", args.scene)
    dados_cena = carregar_cena(caminho_scene)

    scene = moveit_commander.PlanningSceneInterface(synchronous=True)
    rospy.sleep(1.0)

    if args.limpar:
        limpar_obstaculos(scene, dados_cena)
        return 0

    ok = publicar_obstaculos(scene, dados_cena)
    if not ok:
        return 1

    rospy.loginfo("[planning_scene_lab] Cena publicada com %d obstáculos.", len(dados_cena["obstaculos"]))
    if args.manter:
        rospy.spin()
    return 0


if __name__ == "__main__":
    sys.exit(main())