# Kinova Jaco — Percepção Ativa para Preensão (TCC)

Trabalho de Conclusão de Curso em Engenharia de Controle e Automação (UFBA), orientado pelo Prof. André Scolari.

**Pergunta de pesquisa:** com uma câmera RGB-D montada no punho do Kinova Jaco (`j2n6s300`, configuração *eye-in-hand*), selecionar uma segunda vista da câmera reduz as falhas de preensão causadas por oclusões (do próprio braço ou de obstáculos do laboratório) em comparação com uma câmera parada?

**Metodologia:** implementação e validação em simulação (Gazebo + MoveIt + RealSense simulada) seguidas de experimentos no robô real. Comparação controlada e pareada entre vista única e vistas ativas, avaliando taxa de sucesso de preensão, número de vistas, distância percorrida pela câmera, tempo de ciclo e taxa de vistas válidas.

**Referências principais:** Active Grasp (IROS 2022), Multi-View Picking (ICRA 2019), VGN (CoRL 2020), GG-CNN (RSS 2018 / IJRR 2020), `easy_handeye`.

## Roadmap e Fases

| Fase | Branch | Status | Entrega | Arquivos principais |
|---|---|---|---|---|
| 0 — Ambiente e cinemática | `main` | Validada | Container ROS Noetic, FK/DH validado, IK, pose HOME, câmera no Gazebo | `Dockerfile`, `jaco_sim/launch/jaco_realsense.launch`, `jaco_sim/urdf/jaco_with_camera.xacro`, `tests/fk/fk_dh_vs_tf.py`, `tests/ik/ik_kdl_vs_fk.py` |
| 1 — Cena do laboratório | `feat/lab-scene` | Em andamento | Cena de obstáculos (parede, impressora 3D, computador, `mesa_robo`) no Gazebo e na planning scene do MoveIt a partir de `lab_layout.yaml` | `lab_layout.yaml`, `jaco_sim/scripts/gerar_cena.py`, `jaco_sim/worlds/jaco_lab.world`, `jaco_sim/launch/jaco_lab.launch`, `jaco_sim/launch/sim_fake.launch`, `jaco_sim/scripts/planning_scene_lab.py`, `jaco_sim/scripts/teste_movimento.py`, `docs/roteiro-medicao-lab.md` |
| 2 — Calibração hand-eye | `feat/hand-eye-calibration` | Não iniciada | Transformação câmera→efetuador (`T_EC`) em simulação e no robô real | `jaco_perception/{package.xml, launch/handeye_calibration.launch, config/handeye.yaml, scripts/coleta_poses_calibracao.py}`, `tests/perception/test_handeye.py` |
| 3 — Percepção RGB-D | `feat/rgbd-perception` | Não iniciada | Segmentação, estimativa de pose 3D na base e métrica de visibilidade | `jaco_perception/scripts/{deteccao_objeto.py, estimativa_pose.py, visibilidade.py}`, `msg/ObjetoDetectado.msg`, `launch/percepcao.launch`, `tests/perception/test_deteccao.py` |
| 4 — Estimação de preensão (vista única) | `feat/grasp-estimation` | Não iniciada | Baseline de vista única com pré-preensão alcançável e sem colisão no MoveIt | `jaco_grasp/{package.xml, scripts/estimativa_grasp.py, scripts/pre_grasp.py, config/grasp.yaml, launch/grasp.launch}`, `tests/grasp/test_estimativa.py` |
| 5 — Percepção ativa (multi-view) | `feat/active-viewpoint` | Não iniciada | Política de próxima vista respeitando a planning scene | `jaco_active_perception/{package.xml, scripts/next_best_view.py, scripts/laco_percepcao_ativa.py, config/viewpoints.yaml, launch/percepcao_ativa.launch}`, `tests/active/test_laco.py` |
| 6 — Execução e experimentos | `feat/grasp-execution` | Não iniciada | Ciclos completos em simulação e robô real; análise estatística pareada | `jaco_grasp/scripts/{executar_grasp.py, registrar_experimento.py}`, `experiments/{protocolo.md, cenarios.yaml, analise_resultados.py}` |
| 7 — Escrita e defesa | `docs/tcc-writing` | Não iniciada | Texto do TCC, figuras reprodutíveis e roteiro de defesa | `docs/tcc/capitulos/`, `docs/tcc/figuras/`, `docs/apresentacao-defesa.md` |

## Fluxo de branches e validação

- Cada fase é desenvolvida em sua própria branch, criada a partir da branch anterior já validada.
- Merge na `main` apenas após validação em simulação (log + confirmação visual/funcional) e testes automatizados passando.
- Commits seguem Conventional Commits em português (ex.: `feat(sim): adicionar gerador de cena do laboratorio`).

## Ambiente

- **Container:** `kinova_hardware` (ROS 1 Noetic, Ubuntu 20.04, Python 3).
- **Workspace:** `/root/catkin_ws` (repositório montado em `/root/catkin_ws/src/my_workspace`).
- **Validação em simulação (4 terminais no container):**
  - `T1`: Gazebo (`jaco_lab.launch` ou `jaco_realsense.launch`)
  - `T2`: MoveIt / RViz
  - `T3`: Planning scene (`planning_scene_lab.py`)
  - `T4`: Script de teste (com `rosparam set /use_sim_time true`)
- **Testes rápidos sem Gazebo:** `jaco_sim/launch/sim_fake.launch` (`fake_execution:=true`).
- **Robô real:** `kinova_bringup` com `kinova_robotType:=j2n6s300`; scripts de movimento exigem flag `--real` e confirmação explícita (`CONFIRMO`), sempre com botão de emergência acessível.