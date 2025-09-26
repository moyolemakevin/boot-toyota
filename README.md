# Boot Toyota Automation

## TEMS export bot

El script `scripts/tems_export_bot.py` usa Selenium para iniciar sesion en https://tems.tde.com.ec, navegar al modulo de inventario y exportar los datos del dealer "Automotores Carlos Larrea T. Cia. Ltda.".

### Requisitos
- Python 3.10+
- Google Chrome instalado
- `pip install -r requirements.txt`

### Ejecucion
```bash
set TEMS_USER=JHOLGUIN
set TEMS_PASS=Clave123
python scripts/tems_export_bot.py --headless
```

El archivo exportado se descargara en `data/exports`. Ajusta los selectores en el script si la interfaz de TEMS cambia.
