# Roteiro de Medição do Laboratório (Fase 1)

Use este roteiro para substituir todos os valores `# PROVISÓRIO` / `TODO_MEDIR` em `lab_layout.yaml`.

## 1. Definição do referencial (`world` / `j2n6s300_link_base`)

1. Identifique o centro da base circular do Kinova Jaco (`x = 0, y = 0`) e o plano de apoio da base (`z = 0`).
2. Confirme a direção dos eixos `+X` e `+Y` da base física no laboratório (ex.: enviando um pequeno deslocamento conhecido no RViz ou conferindo a marcação frontal do pedestal).
3. Anote se existe flange/suporte elevando a base acima do tampo da `mesa_robo`.

## 2. Tabela de medições (em metros)

Para cada objeto, meça:

- **Dimensões:**
  - `dx`: ao longo de X.
  - `dy`: ao longo de Y.
  - `dz`: altura em Z.
- **Centro geométrico:** `(x, y, z)` relativo ao centro da base do Jaco.

| Obstáculo | `dx` (m) | `dy` (m) | `dz` (m) | Centro `x` (m) | Centro `y` (m) | Centro `z` (m) | Yaw (rad) |
|---|---|---|---|---|---|---|---|
| `mesa_robo` | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR |
| `parede` | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR |
| `impressora_3d` | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR |
| `computador` | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR | TODO_MEDIR |

## 3. Atualização do repositório após medir

1. Preencha os valores reais em `lab_layout.yaml` e remova `medicao: TODO_MEDIR` e os comentários `# PROVISÓRIO`.
2. Regere os arquivos de cena dentro do container:

**[CONTAINER]**

```bash
python3 /root/catkin_ws/src/my_workspace/jaco_sim/scripts/gerar_cena.py
```

3. Rode `pytest tests/sim/test_gerar_cena.py` e valide visualmente no Gazebo + RViz.

---

# 4. Comandos exatos de build e execução

## 4.1. Criar branch e dar permissão de execução

**[HOST] ou [CONTAINER]** — na raiz `/root/catkin_ws/src/my_workspace`:

```bash
git checkout -b feat/lab-scene

chmod +x \
    jaco_sim/scripts/gerar_cena.py \
    jaco_sim/scripts/planning_scene_lab.py \
    jaco_sim/scripts/teste_movimento.py
```

## 4.2. Gerar a cena e rodar o teste unitário (sem ROS rodando)

**[CONTAINER]**

```bash
cd /root/catkin_ws/src/my_workspace

python3 jaco_sim/scripts/gerar_cena.py

pytest -v tests/sim/test_gerar_cena.py
```

## 4.3. Build do workspace

Caso tenha alterado `CMakeLists.txt` ou novos scripts:

**[CONTAINER]**

```bash
cd /root/catkin_ws

catkin_make

source devel/setup.bash
```

## 4.4. Opção A — Validação rápida sem Gazebo (`sim_fake.launch`, 2 terminais)

### Terminal 1

**[CONTAINER — T1]**

```bash
source /root/catkin_ws/devel/setup.bash

roslaunch jaco_sim sim_fake.launch rviz:=true
```

### Terminal 2

**[CONTAINER — T2]**

```bash
source /root/catkin_ws/devel/setup.bash

python3 /root/catkin_ws/src/my_workspace/jaco_sim/scripts/teste_movimento.py
```

## 4.5. Opção B — Validação completa em simulação (4 terminais)

### Terminal 1 — Gazebo

**[CONTAINER — T1]**

```bash
source /root/catkin_ws/devel/setup.bash

roslaunch jaco_sim jaco_lab.launch
```

### Terminal 2 — MoveIt/RViz

**[CONTAINER — T2]**

```bash
source /root/catkin_ws/devel/setup.bash

roslaunch j2n6s300_moveit_config j2n6s300_demo.launch
```

(Se na Fase 0 você usou outro launch para MoveIt + Gazebo com `fake_execution:=false`, use o mesmo da Fase 0 aqui.)

### Terminal 3 — Planning Scene

**[CONTAINER — T3]**

```bash
source /root/catkin_ws/devel/setup.bash

rosparam set /use_sim_time true

python3 /root/catkin_ws/src/my_workspace/jaco_sim/scripts/planning_scene_lab.py --manter
```

### Terminal 4 — Teste de movimento

**[CONTAINER — T4]**

```bash
source /root/catkin_ws/devel/setup.bash

rosparam set /use_sim_time true

python3 /root/catkin_ws/src/my_workspace/jaco_sim/scripts/teste_movimento.py --executar
```