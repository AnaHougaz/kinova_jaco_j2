# Progresso do TCC — Kinova Jaco (Percepção Ativa)

## Fase atual e status
- **Fase 0 — Ambiente e cinemática (`main`):** validada por mim.
- **Fase 1 — Cena do laboratório (`feat/lab-scene`):** entregue (aguardando validação em simulação).

## Decisões tomadas
- **2026-12-07:** Definido `lab_layout.yaml` como única fonte de verdade para geração de `jaco_lab.world` e `jaco_sim/config/planning_scene_lab.yaml`.
- **2026-12-07:** Criado `jaco_sim/launch/sim_fake.launch` para testes rápidos de MoveIt sem Gazebo (`fake_execution:=true`).
- **2026-12-07:** Adotada comparação quantitativa em espaço de juntas (com vs. sem obstáculos) em `teste_movimento.py` para validar o planejamento com desvio de colisão.

## Pendências `TODO_MEDIR` e `TODO_RESULTADO`
- `TODO_MEDIR`: Dimensões e poses reais de `mesa_robo`, `parede`, `impressora_3d` e `computador` em `lab_layout.yaml` (roteiro em `docs/roteiro-medicao-lab.md`).
- `TODO_RESULTADO`: Nenhum experimento executado até o momento.

## Dependências adicionadas ao Dockerfile
- Verificar se `pytest` e `pyyaml` já constam no container; caso contrário, adicionar `python3-pytest` e `python3-yaml` (ou via `pip3`).

## Próximo passo
- Rodar `gerar_cena.py`, `pytest tests/sim/test_gerar_cena.py` e `teste_movimento.py` no container e confirmar `OK fase 1` (ou colar o log de erro).