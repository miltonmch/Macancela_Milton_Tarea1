# Semana 1 — Infraestructura reproducible con Bicep

Ejemplo didáctico original de apoyo a los **tres materiales propios** y la **Tarea 1** de la asignatura *Automatización y Entrega Continua en la Nube*. Mantiene el código en GitHub gratuito y utiliza **exclusivamente el entorno autorizado del laboratorio AZ-400** para operaciones de Azure.

## Estructura

- `main.bicep`: parámetros, validación de entornos, nombre estable, etiquetas y módulo reutilizable.
- `modules/storage.bicep`: cuenta StorageV2 de ejemplo con HTTPS y TLS mínimo.
- `params/dev.bicepparam` y `params/test.bicepparam`: dos configuraciones de entorno.

## Prerrequisitos

1. Git y cuenta gratuita GitHub para versionar el código.
2. VS Code con extensión Bicep y Azure CLI con Bicep habilitado (o las herramientas disponibles en el laboratorio).
3. Acceso **asignado por la UDLA** al laboratorio AZ-400 «Deployments using Azure Bicep templates». Los estudiantes no necesitan una suscripción personal.

## Comprobación local (sin crear recursos)

```bash
az bicep version
az bicep build --file main.bicep
az bicep lint --file main.bicep
az bicep build-params --file params/dev.bicepparam
```

> `build` y `lint` son comprobaciones locales. No prueban permisos ni existencia del grupo de recursos.

## Comprobación y ejecución en laboratorio autorizado

Reemplazar **`<RG_LAB>`** por el grupo de recursos asignado. Ejecutar solo cuando el laboratorio esté disponible y según sus instrucciones.

```bash
az account show --output table
az deployment group validate --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group what-if --resource-group <RG_LAB> --parameters params/dev.bicepparam
az deployment group create --resource-group <RG_LAB> --parameters params/dev.bicepparam
```

Para pruebas repetir con `params/test.bicepparam`, únicamente si el entorno de laboratorio lo permite. Guardar evidencias de compilación, linter, `what-if`, despliegue y nombre final del recurso. Repetir `what-if` para observar si existen cambios previstos.

**Precauciones:** `what-if` presenta una predicción y puede generar falsos positivos; no sustituye la validación final. El despliegue consume recursos del laboratorio. Eliminar recursos **solo** siguiendo la política/instrucciones del laboratorio, nunca borrar el grupo de recursos completo sin autorización.

## Referencias

- Qué es Bicep: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/overview
- Módulos: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/modules
- Parámetros: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/parameter-files
- CLI: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/bicep-cli
- What-if: https://learn.microsoft.com/es-es/azure/azure-resource-manager/bicep/deploy-what-if

## DEBER 1
# Protección de Documentos en Azure Storage con Bicep - Comercial Andina

## Descripción de la solución
Implementación de infraestructura como código (IaC) en **Azure Bicep** reutilizando una única plantilla (`main.bicep`) parametrizada por entorno (`params/dev.bicepparam` y `params/test.bicepparam`) para prevenir la pérdida accidental de documentos mediante:
- **Contenedor privado (`documentos`):** Configurado con `publicAccess: 'None'` y `allowBlobPublicAccess: false`.
- **Eliminación temporal de blobs (*Soft Delete*):** Habilitada en `blobServices` con período de retención parametrizable (`retentionDays`), manteniendo intactas las políticas previas de cifrado, TLS 1.2 y acceso HTTPS.

## Configuración de entornos

| Entorno | Archivo de parámetros | Contenedor | Acceso público | Retención inicial | Retención final |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Desarrollo (`dev`)** | `params/dev.bicepparam` | `documentos` | `None` (Privado) | 7 días | **7 días** |
| **Pruebas (`test`)** | `params/test.bicepparam` | `documentos` | `None` (Privado) | 14 días | **30 días** |

## Resultados de validación
- **`bicep build` y `bicep lint`:** Compilación exitosa sin errores ni advertencias.
- **`bicep snapshot` (solicitud de cambio):** La validación demostró que el incremento a **30 días** afectó exclusivamente a `deleteRetentionPolicy.days` en `test`, manteniendo `dev` en **7 días** sin cambios colaterales.

## Video demostrativo
-  https://youtu.be/nccUOxKzQsA

## DEBER 2
## Ejecuciones del Pipeline (Modo Mantenimiento)

* **Ejecución 1 (Modo mantenimiento activado - Fallida en entrega):** [Enlace a la ejecución 1 en GitHub Actions]
* **Ejecución 2 (Modo mantenimiento desactivado - Satisfactoria):** [Enlace a la ejecución 2 en GitHub Actions]

### ¿Por qué las pruebas unitarias pasan mientras la comprobación de entrega falla?

Las **pruebas unitarias** validan la lógica interna del código de forma aislada y controlada (simulando tanto `MAINTENANCE_MODE=false` como `MAINTENANCE_MODE=true` para confirmar que la aplicación responde 200 o 503 según corresponda). Como ambos comportamientos son correctos a nivel de código, los tests pasan.

Por el contrario, la **comprobación de entrega** evalúa la disponibilidad real de la aplicación desplegada bajo su configuración de entorno activa (`MAINTENANCE_MODE=true`). Al detectar que el servicio devuelve un estado `503` (no disponible para usuarios finales), el *smoke test* bloquea la entrega para evitar desplegar en producción un portal que no puede recibir pedidos.

https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/50149602322
https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/50150540303

## DEBER 3

* **V1:** [Run V1](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986042497)
* **V2:** [Run V2](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986045674)

| Escenario | Entorno | Puerto | Imagen / Digest | Config | Respuesta `/pedidos/limite` | Run GHCR |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| Inicial | `dev` | `8081` | `v2.0` (`sha256:dc37b35c00bbfcc00492c356af5cd0e55def2e51502f06ab964b618d300e6225`) | `LIMITE_PEDIDOS=5` | `{"aplicacion": "portal-pedidos", "version": "2.0", "limite_pedidos": 5, "modo_mantenimiento": false}` | [Run V2](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986045674) |
| Inicial | `test` | `8082` | `v2.0` (`sha256:dc37b35c00bbfcc00492c356af5cd0e55def2e51502f06ab964b618d300e6225`) | Predeterminado | `{"aplicacion": "portal-pedidos", "version": "2.0", "limite_pedidos": 20, "modo_mantenimiento": false}` | [Run V2](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986045674) |
| Recuperación | `dev` | `8081` | `v2.0` (`sha256:dc37b35c00bbfcc00492c356af5cd0e55def2e51502f06ab964b618d300e6225`) | `LIMITE_PEDIDOS=5` | `{"aplicacion": "portal-pedidos", "version": "2.0", "limite_pedidos": 5, "modo_mantenimiento": false}` | [Run V2](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986045674) |
| Recuperación | `test` | `8082` | `v1.0` (`sha256:d85eedbea2f6c4bfb847a483a9890e3f5565acd20eddb82c3ebe8e40d7d013a1`) | Predeterminado | `{"aplicacion": "portal-pedidos", "version": "1.0", "limite_pedidos": 10, "modo_mantenimiento": false}` | [Run V1](https://github.com/miltonmch/Macancela_Milton_Tarea1/actions/runs/51986042497) |