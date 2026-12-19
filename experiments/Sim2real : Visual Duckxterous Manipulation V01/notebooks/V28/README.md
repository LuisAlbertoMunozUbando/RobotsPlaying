# Duckxterous V2.8 · Políticas ABC para DGX Spark GB10

[Notebook](Duckxterous_V28_ABC_GB10.ipynb) · Coordinación de cinco MicroDucks por clonación de comportamiento, con VelStand para locomoción. Adaptación de V2.7 al control. Se conservan los datos de V2.6, el orden de robots, la resolución 160 × 120, el diseño convolucional y el filtro causal. Los pesos se entrenan de nuevo.

## 1. Preparar datos

Usa la carpeta original de Drive de Visual Duckxterous V01. Si ya generaste la corrida en el Spark, reutiliza sus archivos. En la misma carpeta deben estar los siguientes cuatro archivos de la misma ejecución.

- duckxterous_60min.mp4
- duckxterous_60min.dataset.csv
- duckxterous_60min.per_duck.csv
- duckxterous_60min.npz

Para MuJoCo añade Sim2Real_Visual_Duckxterous_Manipulation_V01_Complete.zip sin descomprimir ni recomprimir. La notebook valida su SHA-256 antes de preparar el adaptador. No subas el dataset ni los pesos al repositorio.

## 2. Arrancar en GB10

Desde la raíz de RobotsPlaying actualizada en main, usa el entorno de Jupyter de V27 que ya reconoce CUDA. No reinstales PyTorch. Si falta alguna dependencia instala solo la que falta en ese entorno.

```bash
cd 'experiments/Sim2real : Visual Duckxterous Manipulation V01/notebooks/V28'
export DUCKX_DATA="$HOME/Descargas/santa_factory_output/BalloonRally/DatasetV26"
python -c 'import torch,cv2,pandas,numpy,matplotlib; print(torch.__version__,torch.cuda.get_device_name(0)); print(torch.ones(1,device="cuda"))'
jupyter lab Duckxterous_V28_ABC_GB10.ipynb
```

Con Jupyter ya abierto basta con abrir el archivo. Si el servidor ya estaba iniciado, edita DATA en la primera celda para apuntar a la carpeta correcta. El kernel debe tener permiso de escritura en el directorio de trabajo.

## 3. Ejecutar

1. Reinicia el kernel y ejecuta todo con los valores iniciales. El piloto procesa 600 cuadros y una época en CPU o GPU. Debe aparecer «Exportación verificada».
2. Para probar la integración física cambia LIVE a True y conserva SMOKE=True. Requiere uv, EGL, el proyecto funcional en ~/robotics/microduck_rl con scripts/velstand_bench.py y ~/robotics/microduck_policies/velstand.onnx. Se generan cuatro videos de diez segundos.
3. Para entrenar con los 36,000 cuadros cambia SMOKE a False. Reinicia y ejecuta todo. Se exige CUDA. LIVE=False permite entrenar sin el simulador. Con LIVE=True también se ejecutan cuatro controladores en tres alturas de liberación durante 60 segundos cada uno. Si falla la simulación revisa el .log correspondiente. Los pesos ya están guardados.

También puedes ejecutar la corrida completa desde esta carpeta con el kernel python3 configurado para CUDA y nbconvert instalado.

```bash
DUCKX_SMOKE=0 DUCKX_LIVE=1 jupyter nbconvert --execute --to notebook --ExecutePreprocessor.timeout=-1 --output resultado_ABC.ipynb Duckxterous_V28_ABC_GB10.ipynb
```

## 4. Interpretar

Cada ejecución crea v28_pilot_* o v28_full_*. A.pt recibe estado exacto, P.pt estima estado para B, C.pt consume RGB. Son diccionarios de pesos. metrics.csv contiene errores por robot y equipo. test.npz y comparison.png permiten revisar predicciones. Los CSV de pérdida permiten detectar sobreajuste.

En rollouts.csv busca menor separación media y revisa la fracción de contactos junto con la cobertura de etiquetas válidas. La asistencia del piso sigue activa. El experto opera a 50 Hz y las políticas a 10 Hz. Las cuatro variantes usan cabeza neutral en esta comparación. No atribuyas toda diferencia respecto al experto a la percepción. A frente a B mantiene la misma política. Una sola trayectoria temporal y un piloto breve no validan transferencia al hardware.

## Verificación realizada

Piloto offline en CPU con los primeros 60 segundos reales, una época, 78 ventanas de prueba. MAE del equipo redondeado.

| Modelo | v (m/s) | giro (rad/s) |
|---|---:|---:|
| Media de entrenamiento | 0.0876 | 0.7089 |
| A | 0.0859 | 0.6856 |
| B | 0.0875 | 0.7005 |
| C | 0.0875 | 0.7144 |

Son cifras de diagnóstico. No se ejecutaron aquí los entrenamientos completos ni los rollouts en GB10.
