<!-- ====================== Header ====================== -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=220&section=header&text=Chen%20Yu&fontSize=64&fontColor=ffffff&fontAlignY=36&desc=RoboMaster%20Vision%20%C2%B7%20C%2B%2B%20%C2%B7%20CUDA%20%C2%B7%20TensorRT&descSize=18&descAlignY=58&animation=fadeIn" width="100%" alt="header" />
</p>

<p align="center">
  <a href="https://github.com/oife">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&duration=3000&pause=1000&color=36BCF7&center=true&vCenter=true&width=640&lines=%F0%9F%91%8B+%E4%BD%A0%E5%A5%BD%EF%BC%8C%E6%88%91%E6%98%AF+Chen+Yu;%F0%9F%A4%96+RoboMaster+%E8%A7%86%E8%A7%89%E7%BB%84;%F0%9F%8E%AF+%E8%87%AA%E7%9E%84+%2F+%E8%83%BD%E9%87%8F%E6%9C%BA%E5%85%B3%E8%AF%86%E5%88%AB%E4%B8%8E%E9%A2%84%E6%B5%8B;%E2%9A%A1+%E6%AD%A3%E5%9C%A8%E6%89%8B%E6%90%93+CUDA+%2B+TensorRT+10+%E6%8E%A8%E7%90%86%E9%93%BE%E8%B7%AF" alt="Typing SVG" />
  </a>
</p>

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=oife&label=Profile%20views&color=36BCF7&style=flat-square" alt="profile views" />
  <img src="https://img.shields.io/github/followers/oife?label=Followers&style=flat-square&color=2c5364" alt="followers" />
  <a href="mailto:1814640173@qq.com"><img src="https://img.shields.io/badge/Email-1814640173%40qq.com-203a43?style=flat-square&logo=maildotru&logoColor=white" alt="email" /></a>
</p>

---

### 🧑‍💻 About Me

```cpp
struct ChenYu {
    std::string role      = "RoboMaster 视觉组成员";
    std::string focus[3]  = {"自瞄 Auto-Aim", "能量机关 Auto-Buff", "神经网络部署"};
    std::string learning  = "CUDA 预处理 Kernel + TensorRT 10 零拷贝推理";
    std::string motto     = "先跑通，再对齐，最后压榨每一毫秒。";
};
```

- 🎯 日常在和 **装甲板、能量机关、卡尔曼滤波、弹道解算** 打交道
- 🔬 喜欢把东西拆到最底层：从 `HWC → CHW` 的下标公式，到 `cudaMemcpyAsync` 为什么"没异步"
- 🌱 正在补的课：ONNX 图结构 · CUDA Stream · TensorRT `enqueueV3` · `nsys` / `compute-sanitizer`
- 🎮 也折腾 Unity 视觉仿真、Astro 前端，什么好玩学什么

---

### 🛠️ Tech Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=cpp,c,cmake,python,opencv,pytorch,ros,linux,ubuntu&perline=9" alt="core stack" />
</p>
<p align="center">
  <img src="https://skillicons.dev/icons?i=unity,cs,astro,git,github,vscode,docker&perline=9" alt="tools" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/CUDA-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="CUDA" />
  <img src="https://img.shields.io/badge/TensorRT_10-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="TensorRT" />
  <img src="https://img.shields.io/badge/ONNX-005CED?style=for-the-badge&logo=onnx&logoColor=white" alt="ONNX" />
  <img src="https://img.shields.io/badge/YOLO-111F68?style=for-the-badge&logo=ultralytics&logoColor=white" alt="YOLO" />
  <img src="https://img.shields.io/badge/Eigen-2c5364?style=for-the-badge&logo=cplusplus&logoColor=white" alt="Eigen" />
</p>

---

### 🎯 我在做的视觉链路

```mermaid
flowchart LR
    A["📷 工业相机<br/>海康 / 迈德威视"] --> B["⚡ 预处理<br/>CUDA Kernel"]
    B --> C["🧠 识别<br/>传统视觉 / YOLO + TensorRT"]
    C --> D["📐 位姿解算<br/>PnP"]
    D --> E["📈 跟踪预测<br/>EKF / RANSAC 正弦拟合"]
    E --> F["🎯 弹道补偿<br/>Trajectory"]
    F --> G["🔌 下位机通信<br/>Serial / CAN"]
    G --> H["🤖 云台"]
```

---

### 🚀 Projects

| 项目 | 简介 | 技术 |
| :-- | :-- | :-- |
| 🔥 [**qianli_vision_27**](https://github.com/oife/qianli_vision_27) | 新赛季能量机关（Buff）识别模块，独立 `buff_module` + benchmark 测试 | ![C++](https://img.shields.io/badge/-C++-00599C?style=flat-square&logo=cplusplus&logoColor=white) ![OpenCV](https://img.shields.io/badge/-OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white) |
| 🌀 [**old_rune_detector**](https://github.com/oife/old_rune_detector) | 能量机关识别 + 自瞄：EKF、RANSAC 正弦拟合大符转速、弹道解算 | ![C++](https://img.shields.io/badge/-C++-00599C?style=flat-square&logo=cplusplus&logoColor=white) ![CMake](https://img.shields.io/badge/-CMake-064F8C?style=flat-square&logo=cmake&logoColor=white) |
| 🔍 [**qianli_vision_codereview**](https://github.com/oife/qianli_vision_codereview) | 多兵种视觉框架研读：英雄 / 步兵 / 哨兵 / 无人机，相机 · IMU · CAN 驱动 | ![C++](https://img.shields.io/badge/-C++-00599C?style=flat-square&logo=cplusplus&logoColor=white) ![ROS2](https://img.shields.io/badge/-ROS2-22314E?style=flat-square&logo=ros&logoColor=white) |
| 🏗️ [**qianli_vision_sp**](https://github.com/oife/qianli_vision_sp) | Fork 自同济大学 SuperPower 战队 25 赛季视觉框架 | ![C](https://img.shields.io/badge/-C-A8B9CC?style=flat-square&logo=c&logoColor=black) |
| 🎮 [**rm_vision_simulator**](https://github.com/oife/rm_vision_simulator) | 基于 Unity 的 rm_vision 视觉仿真环境 | ![Unity](https://img.shields.io/badge/-Unity-000000?style=flat-square&logo=unity&logoColor=white) ![C#](https://img.shields.io/badge/-C%23-512BD4?style=flat-square&logo=dotnet&logoColor=white) |
| 📚 [**visual_learning**](https://github.com/oife/visual_learning) | 视觉学习笔记：图像处理、相机标定、ROS2 | ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) ![ROS2](https://img.shields.io/badge/-ROS2-22314E?style=flat-square&logo=ros&logoColor=white) |
| 🪐 [**AstroLearning**](https://github.com/oife/AstroLearning) | Astro 前端练手 | ![Astro](https://img.shields.io/badge/-Astro-BC52EE?style=flat-square&logo=astro&logoColor=white) |

---

### 🌱 Currently Learning：TensorRT 最小推理闭环

> 只学能直接服务于推理闭环的最小集合，每一步都有硬性验收红线。

- [ ] **ONNX 图结构与张量排布** — 手写 `HWC→CHW`，与 `blobFromImage` 误差 `< 1e-6`
- [ ] **CUDA 内存与异步流** — 锁页内存 vs 普通内存测速，`nsys` 抓时间线
- [ ] **CUDA 预处理 Kernel** — BGR2RGB + 归一化 + HWC2CHW 融合，GPU/CPU 误差 `< 1e-5`
- [ ] **`trtexec` 与 TensorRT 10 骨架** — 反序列化 `.engine`，打印 IO 张量元数据
- [ ] **端到端异步推理** — 单 Stream 零拷贝 `enqueueV3`，与 ONNX Runtime 精度对齐，`compute-sanitizer` 0 errors

---

### 📊 GitHub Stats

<p align="center">
  <img height="165" src="https://github-readme-stats.vercel.app/api?username=oife&show_icons=true&theme=tokyonight&hide_border=true&bg_color=0d1117" alt="stats" />
  <img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=oife&layout=compact&langs_count=8&theme=tokyonight&hide_border=true&bg_color=0d1117" alt="top langs" />
</p>
<p align="center">
  <img src="https://streak-stats.demolab.com?user=oife&theme=tokyonight&hide_border=true&background=0d1117" alt="streak" />
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/oife/oife/output/github-snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/oife/oife/output/github-snake.svg" />
    <img alt="github contribution snake" src="https://raw.githubusercontent.com/oife/oife/output/github-snake.svg" />
  </picture>
</p>

<!-- ====================== Footer ====================== -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=120&section=footer" width="100%" alt="footer" />
</p>
