# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)
- Preparación del entorno (Partes 0 a B)
    + Se han desplegrado los 3 servicios en Docker Compose, los puertos en los que se han desplegado son distintos a los descritos en la práctica. En mi sistema estos son:  citas-api (puerto 18000), mailpit (18025 web/API, 11025 SMTP) y postgres (15432, healthy). La evidencia de esto ha sido guardada en docs/evidencias/lab2/E3_20261217T170707Z.txt
- Mapa de componentes (Paso B4)
    + ServicioCitas está marcado con 3 flechas rojas: PostgreSQL, SMTP/Mailpit y el reloj del sistema (datetime.now()). Esto implica que no se puede probar reservar ni cancelar de manera unitaria, rápida y aislada sin arrancar Docker o sustituir/inyectar las dependencias necesarias.
- Linea base en SonarQube (PasoC.1/E4)
    + Haciendo uso del análisis proporcionado por la herramienta online de analisis de proyectos utilizada en la practica previa hemos podido tomar diferentes datos de relevnacia como la deuda tecnica, todos los datos recopilados han sido redactados en formato JSON en la evidencia E4 localizada en docs/evidencias/lab2/E4_20261221T101845Z.txt (Hay una evidencia de error, la clave que se tomó para el comando de analisis era erróneo).
- Ruff y complejidad ciclomática V(G) (Paso C2)
    + ruff check src: 1 error (B904 en src/citas_api/servicio_citas.py:79, raise HTTPException(...) sin from err/from None).
    
    + Complejidad reportada por Ruff (C901)crear_tablas (línea 40): 3
    reservar (línea 67): 13 
    cancelar (línea 143): 5
    historial (línea 176): 2
    Suma en servicio_citas.py: 23.
    + Cálculo manual de cancelar: P = 4 decisiones (if fila is None, if fila.estado != "activa", if fila.inicio < datetime.now(), if fila.inicio - datetime.now() < timedelta(hours=24)), así que V(G) = P + 1 = 5.
- Hotspots, bus factor y Conventional Commits (Paso C.3/E5)
    + src/citas_api/servicio_citas.py: 10 commits × 23 = 230 (es el hotspot).
    + src/citas_api/main.py: 3 commits × 0 (sin C901 > 1 en Ruff) = 0
    + Bus factor en servicio_citas.py: Marta Ruiz hizo 8 de 10 commits (80%) y Óscar Lema 2 de 10 (20%).
    + Conventional Commits: solo 1 de 10 commits sobre servicio_citas.py (fix: cardiología dura 45 minutos) sigue el formato.   
- Ratio de deuda técnica (Paso C.4)
    + El ratio viene dado por (36/(30*622)) que da como resultado 0.00193, un 0.19% (redondeando a 0.2% tenemos que coincide con el sqale_debt_ratio de la E4). Tenemos una clasificacion de A (< 5%). No refleja el miedo del equipo a tocar el codigo porque el ratio solamente mide code smells locales y no el acoplamiento, la falta de pruebas ni el bus factor.
- Vulnerabilidad en historial (Paso C.5)
    + historial interpola el telefono en un f-string (WHERE telefono = '{tel}')
    + Prueba: 600111333 devolvió [], mientras que x' OR '1'='1 devolvió la cita id: 1 de otro paciente (exposición de datos de salud, categoría especial del RGPD).

## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
