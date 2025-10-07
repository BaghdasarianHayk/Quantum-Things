# Design Document

## Overview

Этот документ описывает архитектуру симуляционной платформы для моделирования топологических свойств фотонных систем на основе квантовых точек. Платформа построена на модульной архитектуре с четким разделением ответственности между компонентами.

### Ключевые принципы дизайна

1. **Модульность**: Разделение на независимые модули (оптика, эксперименты, I/O)
2. **Расширяемость**: Легкое добавление новых топологий и типов экспериментов
3. **Воспроизводимость**: Строгий контроль random seeds и версий
4. **Производительность**: Использование NumPy для векторизованных операций
5. **Тестируемость**: Каждый компонент имеет четкий интерфейс для unit-тестирования

### Технологический стек

- **Python 3.10+**: Основной язык с type hints
- **NumPy/SciPy**: Линейная алгебра и унитарные операции
- **Pandas**: Структурирование и анализ результатов
- **Matplotlib**: Визуализация
- **pytest**: Тестирование
- **joblib**: Параллелизация
- **tqdm**: Progress bars

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLI / Jupyter Interface                  │
│                    (run_experiment.py / demo.ipynb)          │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌─────────────┐  ┌──────────────┐  ┌─────────────┐
│   Config    │  │ Experiments  │  │    I/O      │
│   Module    │  │   Module     │  │   Module    │
└─────────────┘  └──────┬───────┘  └─────────────┘
                        │
                        ▼
                ┌───────────────┐
                │    Optics     │
                │    Module     │
                │ (BS, Phases,  │
                │  Topology)    │
                └───────────────┘
```

### Module Responsibilities

#### 1. Config Module (`src/config.py`)
- Централизованное хранение параметров
- Валидация конфигурации
- Загрузка из файлов и CLI аргументов

#### 2. Optics Module (`src/optics/`)
- **bs.py**: Beam splitter унитарные матрицы
- **phases.py**: Фазовые сдвиги и шум
- **topology_builder.py**: Построение полной унитарной матрицы системы

#### 3. Experiments Module (`src/experiments/`)
- **single_photon.py**: Однофотонные эксперименты
- **multi_photon.py**: Многофотонные эксперименты (опционально)
- **metrics.py**: Вычисление метрик (энтропия, геометрическая фаза, KL-дивергенция)

#### 4. I/O Module (`src/io/`)
- **save_results.py**: Сохранение в CSV/JSON/NPZ
- **load_results.py**: Загрузка результатов для анализа

## Components and Interfaces

### 1. Beam Splitter Component

**File**: `src/optics/bs.py`

**Purpose**: Создание унитарных матриц для beam splitters

**Key Classes/Functions**:

```python
def create_beam_splitter(reflectivity: float = 0.5) -> np.ndarray:
    """
    Создает унитарную матрицу 2x2 для beam splitter.
    
    Для 50/50 BS используется матрица:
    BS = (1/√2) * [[1,  i],
                   [i,  1]]
    
    Args:
        reflectivity: Коэффициент отражения (0.5 для 50/50)
    
    Returns:
        Унитарная матрица 2x2
    """

def verify_unitarity(matrix: np.ndarray, tol: float = 1e-10) -> bool:
    """Проверяет унитарность матрицы: U†U = I"""
```

**Design Decisions**:
- Используем стандартную конвенцию с мнимой единицей для фазовых соотношений
- Поддержка произвольного коэффициента отражения для будущих расширений
- Строгая проверка унитарности для валидации

### 2. Phase Shifter Component

**File**: `src/optics/phases.py`

**Purpose**: Применение фазовых сдвигов и моделирование шума

**Key Classes/Functions**:

```python
def create_phase_shift(phases: np.ndarray) -> np.ndarray:
    """
    Создает диагональную матрицу фазовых сдвигов.
    
    Args:
        phases: Массив фаз для каждого канала
    
    Returns:
        Диагональная матрица exp(i*phases)
    """

def add_phase_noise(phases: np.ndarray, 
                   noise_std: float, 
                   rng: np.random.Generator) -> np.ndarray:
    """
    Добавляет гауссовский шум к фазам.
    
    Args:
        phases: Исходные фазы
        noise_std: Стандартное отклонение шума
        rng: Random number generator для воспроизводимости
    
    Returns:
        Зашумленные фазы
    """

def create_polarization_rotation(angle: float, axis: str = 'z') -> np.ndarray:
    """
    Создает унитарную матрицу ротации поляризации.
    
    Args:
        angle: Угол ротации в радианах
        axis: Ось ротации ('x', 'y', 'z')
    
    Returns:
        Унитарная матрица 2x2 ротации
    """
```

**Design Decisions**:
- Фазовый шум моделируется как гауссовское распределение
- Поляризационные ошибки — унитарные ротации в базисе Паули
- Использование NumPy Generator для современного API random

### 3. Topology Builder Component

**File**: `src/optics/topology_builder.py`

**Purpose**: Построение полной унитарной матрицы системы для различных топологий

**Key Classes/Functions**:

```python
class TopologyBuilder:
    """Строит унитарную матрицу для заданной топологии."""
    
    def __init__(self, n_modes: int, topology_type: str, 
                 topology_params: dict, rng: np.random.Generator):
        """
        Args:
            n_modes: Число оптических мод (2^n_bs)
            topology_type: Тип топологии ('linear', 'loop', 'cross', 'random', 'custom')
            topology_params: Дополнительные параметры топологии
            rng: Random generator
        """
    
    def build_unitary(self) -> np.ndarray:
        """
        Строит полную унитарную матрицу системы.
        
        Returns:
            Унитарная матрица размером n_modes x n_modes
        """
    
    def _build_linear(self) -> np.ndarray:
        """Последовательная цепочка BS."""
    
    def _build_loop(self) -> np.ndarray:
        """Циклическая топология с обратной связью."""
    
    def _build_cross(self) -> np.ndarray:
        """Перекрестные соединения."""
    
    def _build_random(self) -> np.ndarray:
        """Случайные соединения (воспроизводимые через seed)."""
    
    def _build_custom(self, adjacency: np.ndarray) -> np.ndarray:
        """Пользовательская топология из adjacency matrix."""
```

**Design Decisions**:
- Топология строится поэтапно: каждый слой — набор BS операций
- Для linear: N-1 слоев последовательных BS
- Для loop: добавляется обратная связь через фазовый сдвиг
- Для random: используется seed для воспроизводимости случайных соединений
- Custom топология загружается из JSON с adjacency matrix

**Topology Encoding**:
- Linear: `[BS(0,1), BS(2,3), ...] -> [BS(1,2), BS(3,4), ...] -> ...`
- Loop: Linear + обратная связь последнего выхода на первый вход
- Cross: Чередование пар `[BS(0,2), BS(1,3), ...] -> [BS(0,1), BS(2,3), ...]`
- Random: Случайная перестановка пар на каждом слое

### 4. Single Photon Experiment Component

**File**: `src/experiments/single_photon.py`

**Purpose**: Моделирование распространения одного фотона

**Key Classes/Functions**:

```python
class SinglePhotonExperiment:
    """Эксперимент с одним фотоном в path-encoding."""
    
    def __init__(self, topology_builder: TopologyBuilder,
                 noise_params: dict, rng: np.random.Generator):
        """
        Args:
            topology_builder: Построитель топологии
            noise_params: Параметры шума (phase_std, polarization_std)
            rng: Random generator
        """
    
    def run(self) -> ExperimentResult:
        """
        Выполняет эксперимент.
        
        Returns:
            ExperimentResult с амплитудами, вероятностями, метриками
        """
    
    def _create_initial_state(self, n_modes: int) -> np.ndarray:
        """Создает начальное состояние |0⟩ = [1, 0, 0, ...]"""
    
    def _apply_noise(self, unitary: np.ndarray) -> np.ndarray:
        """Применяет шум к унитарной матрице."""
    
    def _compute_output_state(self, unitary: np.ndarray, 
                             initial_state: np.ndarray) -> np.ndarray:
        """Вычисляет выходное состояние: |ψ_out⟩ = U|ψ_in⟩"""
    
    def _compute_probabilities(self, amplitudes: np.ndarray) -> np.ndarray:
        """Вычисляет вероятности: P_i = |amplitude_i|²"""

@dataclass
class ExperimentResult:
    """Результат эксперимента."""
    amplitudes: np.ndarray
    probabilities: np.ndarray
    metrics: dict
    metadata: dict
```

**Design Decisions**:
- Начальное состояние: один фотон в моде 0
- Шум применяется к унитарной матрице перед эволюцией
- Результаты упакованы в dataclass для типобезопасности
- Метаданные включают seed, timestamp, параметры

### 5. Metrics Component

**File**: `src/experiments/metrics.py`

**Purpose**: Вычисление физических метрик

**Key Functions**:

```python
def compute_shannon_entropy(probabilities: np.ndarray) -> float:
    """
    Вычисляет энтропию Шеннона распределения.
    
    H = -Σ p_i log₂(p_i)
    
    Args:
        probabilities: Распределение вероятностей
    
    Returns:
        Энтропия в битах
    """

def compute_geometric_phase(unitaries: List[np.ndarray], 
                           initial_state: np.ndarray) -> float:
    """
    Вычисляет геометрическую фазу для замкнутого цикла.
    
    Для серии унитарных операций U₁, U₂, ..., Uₖ:
    φ_geom = arg(⟨ψ₀|Uₖ...U₂U₁|ψ₀⟩) - φ_dynamic
    
    где φ_dynamic = Σ E_i * t_i (предполагаем равные временные шаги)
    
    Args:
        unitaries: Список унитарных матриц в цикле
        initial_state: Начальное состояние
    
    Returns:
        Геометрическая фаза в радианах
    """

def compute_kl_divergence(p: np.ndarray, q: np.ndarray) -> float:
    """
    Вычисляет KL-дивергенцию между двумя распределениями.
    
    D_KL(P||Q) = Σ p_i log(p_i / q_i)
    
    Args:
        p: Первое распределение (чистое)
        q: Второе распределение (зашумленное)
    
    Returns:
        KL-дивергенция
    """

def compute_fidelity(state1: np.ndarray, state2: np.ndarray) -> float:
    """
    Вычисляет fidelity между двумя квантовыми состояниями.
    
    F = |⟨ψ₁|ψ₂⟩|²
    
    Args:
        state1: Первое состояние
        state2: Второе состояние
    
    Returns:
        Fidelity [0, 1]
    """
```

**Design Decisions**:
- Энтропия Шеннона измеряет "разброс" выходного распределения
- Геометрическая фаза вычисляется для замкнутых циклов (loop topology)
- KL-дивергенция оценивает влияние шума на распределение
- Fidelity измеряет близость квантовых состояний

**Geometric Phase Calculation**:
Для упрощения, предполагаем:
1. Замкнутый цикл: серия унитарных операций возвращает в исходное состояние
2. Динамическая фаза: φ_dyn = 0 для симметричных схем
3. Геометрическая фаза: φ_geom = arg(⟨ψ₀|U_total|ψ₀⟩)

### 6. Configuration Component

**File**: `src/config.py`

**Purpose**: Централизованное управление конфигурацией

**Key Classes**:

```python
@dataclass
class ExperimentConfig:
    """Конфигурация эксперимента."""
    
    # Topology parameters
    n_beam_splitters: int = 3
    topology_type: str = 'linear'  # 'linear', 'loop', 'cross', 'random', 'custom'
    topology_params: dict = field(default_factory=dict)
    
    # Noise parameters
    phase_noise_std: float = 0.0
    polarization_noise_std: float = 0.0
    local_perturbations: dict = field(default_factory=dict)
    
    # Experiment parameters
    n_runs: int = 1
    seed: int = 42
    parallel: bool = False
    n_jobs: int = -1
    
    # Output parameters
    output_dir: str = 'results'
    save_csv: bool = True
    save_npz: bool = True
    save_plots: bool = False
    
    def validate(self) -> None:
        """Валидирует конфигурацию."""
        if self.n_beam_splitters < 1:
            raise ValueError("n_beam_splitters must be >= 1")
        if self.topology_type not in ['linear', 'loop', 'cross', 'random', 'custom']:
            raise ValueError(f"Unknown topology type: {self.topology_type}")
        if self.phase_noise_std < 0:
            raise ValueError("phase_noise_std must be >= 0")
    
    @classmethod
    def from_dict(cls, config_dict: dict) -> 'ExperimentConfig':
        """Создает конфигурацию из словаря."""
    
    @classmethod
    def from_json(cls, json_path: str) -> 'ExperimentConfig':
        """Загружает конфигурацию из JSON файла."""
    
    def to_dict(self) -> dict:
        """Конвертирует в словарь."""
```

**Design Decisions**:
- Использование dataclass для автоматической генерации __init__, __repr__
- Валидация при создании объекта
- Поддержка загрузки из JSON и словаря
- Значения по умолчанию для быстрого старта

### 7. I/O Components

**File**: `src/io/save_results.py`

**Purpose**: Сохранение результатов экспериментов

**Key Functions**:

```python
def save_results_csv(results: List[ExperimentResult], 
                    output_path: str,
                    config: ExperimentConfig) -> None:
    """
    Сохраняет результаты в CSV.
    
    CSV Format:
    run_id, topology, seed, params, amplitudes, probabilities, metrics
    
    где params, amplitudes, probabilities, metrics — JSON strings
    """

def save_results_npz(results: List[ExperimentResult],
                    output_path: str) -> None:
    """
    Сохраняет результаты в бинарном формате NPZ.
    
    Структура:
    - amplitudes: array shape (n_runs, n_modes) complex
    - probabilities: array shape (n_runs, n_modes) float
    - metrics: dict of arrays
    - metadata: dict
    """

def save_metadata(config: ExperimentConfig, 
                 output_path: str) -> None:
    """
    Сохраняет метаданные эксперимента.
    
    Включает:
    - Python version
    - Library versions (numpy, scipy, etc.)
    - Timestamp
    - Config parameters
    """
```

**File**: `src/io/load_results.py`

**Purpose**: Загрузка результатов для анализа

```python
def load_results_csv(csv_path: str) -> pd.DataFrame:
    """Загружает результаты из CSV в DataFrame."""

def load_results_npz(npz_path: str) -> dict:
    """Загружает результаты из NPZ."""

def load_metadata(metadata_path: str) -> dict:
    """Загружает метаданные."""
```

## Data Models

### ExperimentResult

```python
@dataclass
class ExperimentResult:
    """Результат одного эксперимента."""
    
    # Core data
    amplitudes: np.ndarray          # Complex amplitudes, shape (n_modes,)
    probabilities: np.ndarray       # Probabilities, shape (n_modes,)
    
    # Metrics
    metrics: dict                   # {'shannon_entropy': float, 
                                    #  'geometric_phase': float,
                                    #  'kl_divergence': float, ...}
    
    # Metadata
    metadata: dict                  # {'run_id': int, 'seed': int,
                                    #  'topology': str, 'timestamp': str, ...}
```

### TopologySpec

```python
@dataclass
class TopologySpec:
    """Спецификация топологии."""
    
    topology_type: str              # 'linear', 'loop', 'cross', 'random', 'custom'
    n_beam_splitters: int
    adjacency_matrix: Optional[np.ndarray] = None  # For custom topology
    params: dict = field(default_factory=dict)     # Additional parameters
```

## Error Handling

### Error Hierarchy

```python
class PhotonicSimError(Exception):
    """Base exception for photonic simulation."""

class ConfigurationError(PhotonicSimError):
    """Invalid configuration."""

class TopologyError(PhotonicSimError):
    """Invalid topology specification."""

class UnitarityError(PhotonicSimError):
    """Unitarity check failed."""

class ComputationError(PhotonicSimError):
    """Error during computation."""
```

### Error Handling Strategy

1. **Validation Errors**: Raise immediately при создании объектов
2. **Computation Errors**: Логировать и продолжать для batch runs
3. **I/O Errors**: Retry logic для file operations
4. **Unitarity Violations**: Строгая проверка, raise UnitarityError

## Testing Strategy

### Unit Tests

**test_bs.py**:
- Проверка унитарности BS матрицы
- Проверка 50/50 splitting ratio
- Проверка фазовых соотношений

**test_phases.py**:
- Проверка диагональности phase shift матрицы
- Проверка распределения шума
- Проверка поляризационных ротаций

**test_topology.py**:
- Проверка размерности матриц для каждой топологии
- Проверка унитарности полной матрицы
- Проверка воспроизводимости random топологии

**test_single_photon.py**:
- Проверка нормировки вероятностей
- Проверка начального состояния
- Проверка применения шума

**test_metrics.py**:
- Проверка энтропии для uniform distribution
- Проверка KL-дивергенции для идентичных распределений
- Проверка fidelity для идентичных состояний

### Integration Tests

**test_end_to_end.py**:
- Полный run эксперимента
- Проверка сохранения и загрузки результатов
- Проверка параллельного выполнения

### Test Data

- Используем фиксированные seeds для воспроизводимости
- Создаем fixture для стандартных конфигураций
- Используем pytest.mark.parametrize для тестирования разных топологий

## Performance Considerations

### Optimization Strategies

1. **Vectorization**: Использование NumPy для всех матричных операций
2. **Parallelization**: joblib для параллельных runs
3. **Memory**: Использование float32 для больших симуляций (опционально)
4. **Caching**: Кэширование унитарных матриц для повторяющихся топологий

### Scalability

- **Small scale** (N_bs ≤ 5): ~32 modes, быстрые вычисления
- **Medium scale** (N_bs = 6-8): ~256 modes, требует оптимизации
- **Large scale** (N_bs > 8): sparse matrices, специальные алгоритмы

## Visualization Design

### Plot Types

1. **Probability Bar Chart**:
   - X-axis: Output mode index
   - Y-axis: Probability
   - Multiple bars для сравнения разных runs/топологий

2. **Amplitude Heatmap**:
   - 2D heatmap: Real vs Imaginary parts
   - Color scale: magnitude

3. **Noise Sweep Plot**:
   - X-axis: Noise level (std)
   - Y-axis: Metric value (entropy, KL-divergence)
   - Multiple lines для разных топологий

4. **Topology Comparison**:
   - Grouped bar chart
   - X-axis: Topology type
   - Y-axis: Metric value
   - Error bars для multiple runs

### Matplotlib Style

```python
# Custom style for publication-quality plots
plt.style.use('seaborn-v0_8-paper')
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 12
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['axes.titlesize'] = 16
```

## CLI Design

### run_experiment.py Interface

```bash
python run_experiment.py \
    --config config.json \
    --n_runs 100 \
    --out_dir results/experiment_001 \
    --seed 42 \
    --parallel \
    --n_jobs 4 \
    --topology linear \
    --n_bs 4 \
    --phase_noise 0.1 \
    --save_plots
```

### Arguments

- `--config`: Path to JSON config (overrides other args)
- `--n_runs`: Number of independent runs
- `--out_dir`: Output directory
- `--seed`: Random seed
- `--parallel`: Enable parallel execution
- `--n_jobs`: Number of parallel jobs (-1 for all cores)
- `--topology`: Topology type
- `--n_bs`: Number of beam splitters
- `--phase_noise`: Phase noise std
- `--polarization_noise`: Polarization noise std
- `--save_plots`: Generate and save plots

## Notebook Design

### demo.ipynb Structure

1. **Setup**: Imports, configuration
2. **Example 1**: Single run, linear topology
3. **Example 2**: Comparison of 4 topologies
4. **Example 3**: Noise sweep analysis
5. **Example 4**: Custom topology from adjacency matrix
6. **Example 5**: Geometric phase calculation for loop topology
7. **Visualization**: All plot types
8. **Export**: Save results to CSV

## Dependencies and Versions

```
numpy>=1.24.0
scipy>=1.10.0
pandas>=2.0.0
matplotlib>=3.7.0
tqdm>=4.65.0
joblib>=1.2.0
pytest>=7.3.0
jupyter>=1.0.0
```

Optional:
```
qutip>=4.7.0
kwant>=1.4.0
```

## Future Extensions

### Phase 2 Features

1. **Multi-photon experiments**: Fock states, Hong-Ou-Mandel interference
2. **Tight-binding models**: Integration with kwant
3. **Density matrix formalism**: Mixed states, decoherence
4. **Advanced topologies**: Mach-Zehnder interferometers, nested loops
5. **GPU acceleration**: CuPy for large-scale simulations
6. **Interactive visualization**: Plotly/Dash dashboard

### Research Applications

1. **Topological invariants**: Chern numbers, winding numbers
2. **Entanglement measures**: Concurrence, negativity
3. **Quantum walks**: Discrete-time quantum walks on graphs
4. **Boson sampling**: Validation against classical complexity bounds
