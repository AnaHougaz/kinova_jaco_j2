#!/usr/bin/env python3
"""Comprova que o MoveIt planeja em volta dos obstáculos da cena do laboratório."""

import argparse
import os
import sys

import moveit_commander
import numpy as np
import rospy
import yaml
from geometry_msgs.msg import Pose

from planning_scene_lab import carregar_cena, limpar_obstaculos, publicar_obstaculos


def criar_pose(cfg_pose: dict) -> Pose:
    pose = Pose()
    pose.position.x, pose.position.y, pose.position.z = [float(v) for v in cfg_pose["posicao"]]
    (
        pose.orientation.x,
        pose.orientation.y,
        pose.orientation.z,
        pose.orientation.w,
    ) = [float(v) for v in cfg_pose["orientacao_xyzw"]]
    return pose


def extrair_pontos_juntas(plano) -> np.ndarray:
    """Compatível com o retorno de MoveGroupCommander.plan() no ROS Noetic."""
    trajetoria = plano[1] if isinstance(plano, tuple) else plano
    pontos = [p.positions for p in trajetoria.joint_trajectory.points]
    return np.array(pontos, dtype=float)


def comprimento_juntas(pontos: np.ndarray) -> float:
    if len(pontos) < 2:
        return 0.0
    diffs = np.diff(pontos, axis=0)
    return float(np.sum(np.linalg.norm(diffs, axis=1)))


def distancia_media_trajetorias(pts_a: np.ndarray, pts_b: np.ndarray) -> float:
    """Compara duas trajetórias reamostradas para o mesmo número de pontos."""
    n = max(len(pts_a), len(pts_b), 2)
    t_a = np.linspace(0.0, 1.0, len(pts_a))
    t_b = np.linspace(0.0, 1.0, len(pts_b))
    t_comum = np.linspace(0.0, 1.0, n)

    interp_a = np.column_stack([np.interp(t_comum, t_a, pts_a[:, j]) for j in range(pts_a.shape[1])])
    interp_b = np.column_stack([np.interp(t_comum, t_b, pts_b[:, j]) for j in range(pts_b.shape[1])])
    return float(np.mean(np.linalg.norm(interp_a - interp_b, axis=1)))


def planejar_entre_poses(grupo: moveit_commander.MoveGroupCommander, pose_origem: Pose, pose_destino: Pose):
    grupo.set_pose_target(pose_origem)
    sucesso_orig, plano_orig, _, _ = grupo.plan()
    if not sucesso_orig or len(plano_orig.joint_trajectory.points) == 0:
        raise RuntimeError("Falha ao planejar até pose_origem.")

    # Define o estado inicial do próximo planejamento como o fim da pose_origem
    estado_intermediario = grupo.get_current_state()
    nomes_juntas = plano_orig.joint_trajectory.joint_names
    posicoes_finais = plano_orig.joint_trajectory.points[-1].positions
    mapa_juntas = dict(zip(nomes_juntas, posicoes_finais))

    novas_posicoes = list(estado_intermediario.joint_state.position)
    for idx, nome in enumerate(estado_intermediario.joint_state.name):
        if nome in mapa_juntas:
            novas_posicoes[idx] = mapa_juntas[nome]
    estado_intermediario.joint_state.position = tuple(novas_posicoes)

    grupo.set_start_state(estado_intermediario)
    grupo.set_pose_target(pose_destino)
    sucesso_dest, plano_dest, _, _ = grupo.plan()
    grupo.clear_pose_targets()
    grupo.set_start_state_to_current_state()

    if not sucesso_dest or len(plano_dest.joint_trajectory.points) == 0:
        raise RuntimeError("Falha ao planejar de pose_origem até pose_destino.")

    return plano_dest


def main() -> int:
    raiz_padrao = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    parser = argparse.ArgumentParser(description="Valida planejamento com e sem obstáculos do laboratório.")
    parser.add_argument("--layout", default=os.path.join(raiz_padrao, "lab_layout.yaml"))
    parser.add_argument("--scene", default=os.path.join(raiz_padrao, "jaco_sim", "config", "planning_scene_lab.yaml"))
    parser.add_argument("--executar", action="store_true", help="Executa a trajetória com obstáculos após planejar.")
    parser.add_argument("--real", action="store_true", help="Obrigatório para movimentação no robô real.")
    args, _ = parser.parse_known_args()

    if args.real:
        confirmacao = input("ATENÇÃO: modo --real ativo. Botão de emergência acessível? Digite CONFIRMO: ").strip()
        if confirmacao != "CONFIRMO":
            print("Execução cancelada pelo operador.")
            return 1

    with open(args.layout, "r", encoding="utf-8") as arq:
        layout = yaml.safe_load(arq)
    dados_cena = carregar_cena(args.scene)

    cfg_robo = layout["robo"]
    cfg_teste = layout["teste_movimento"]

    vel_max = min(float(cfg_robo["velocidade_max"]), 0.1)
    acc_max = min(float(cfg_robo["aceleracao_max"]), 0.1)

    moveit_commander.roscpp_initialize(sys.argv)
    rospy.init_node("teste_movimento_lab", anonymous=True)

    grupo = moveit_commander.MoveGroupCommander(cfg_robo["grupo_planejamento"])
    grupo.set_end_effector_link(cfg_robo["end_effector"])
    grupo.set_max_velocity_scaling_factor(vel_max)
    grupo.set_max_acceleration_scaling_factor(acc_max)
    grupo.set_planning_time(float(cfg_robo["tempo_planejamento_s"]))

    scene = moveit_commander.PlanningSceneInterface(synchronous=True)
    rospy.sleep(1.0)

    pose_origem = criar_pose(cfg_teste["pose_origem"])
    pose_destino = criar_pose(cfg_teste["pose_destino"])

    # 1) Planejamento SEM obstáculos
    limpar_obstaculos(scene, dados_cena)
    rospy.loginfo("[teste_movimento] Planejando SEM obstáculos...")
    plano_livre = planejar_entre_poses(grupo, pose_origem, pose_destino)
    pts_livre = extrair_pontos_juntas(plano_livre)

    # 2) Planejamento COM obstáculos
    if not publicar_obstaculos(scene, dados_cena):
        rospy.logerr("[teste_movimento] Não foi possível publicar a planning scene.")
        return 1

    rospy.loginfo("[teste_movimento] Planejando COM obstáculos...")
    plano_cena = planejar_entre_poses(grupo, pose_origem, pose_destino)
    pts_cena = extrair_pontos_juntas(plano_cena)

    comp_livre = comprimento_juntas(pts_livre)
    comp_cena = comprimento_juntas(pts_cena)
    diff_media = distancia_media_trajetorias(pts_livre, pts_cena)
    tol = float(cfg_teste["tolerancia_diferenca_trajetoria_rad"])

    rospy.loginfo("==============================================")
    rospy.loginfo("Trajetória SEM cena: %d pontos | comprimento = %.4f rad", len(pts_livre), comp_livre)
    rospy.loginfo("Trajetória COM cena: %d pontos | comprimento = %.4f rad", len(pts_cena), comp_cena)
    rospy.loginfo("Diferença média entre trajetórias: %.4f rad (tolerância: %.4f rad)", diff_media, tol)
    rospy.loginfo("==============================================")

    if diff_media < tol:
        rospy.logwarn(
            "[teste_movimento] Trajetórias ficaram muito próximas. Ajuste pose_origem/pose_destino em lab_layout.yaml "
            "para garantir que a linha reta cruze um obstáculo."
        )
        return 1

    rospy.loginfo("[teste_movimento] APROVADO: trajetória com obstáculos difere da trajetória livre e evita colisões.")

    if args.executar:
        rospy.loginfo("[teste_movimento] Executando trajetória COM obstáculos (vel=%.2f, acc=%.2f)...", vel_max, acc_max)
        grupo.execute(plano_cena, wait=True)
        grupo.stop()

    return 0


if __name__ == "__main__":
    sys.exit(main())