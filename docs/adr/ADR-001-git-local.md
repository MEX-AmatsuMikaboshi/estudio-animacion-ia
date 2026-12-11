# ADR-001 — Git local que guarda solo texto y código

- Estado: ACEPTADA.
- Autor y ámbito: decisión técnica del agente (Claude), dentro de H-012 (adoptar la metodología). No es una decisión del usuario.
- Fecha: 2026-12-08.

## Contexto

El método pide un punto recuperable antes de acumular cambios (`docs/METODOLOGIA.md`, capítulo 8, paso 4). El proyecto no tenía Git. Ocupa unos 8 GB, casi todo binario: `.npz` (2,8 GB), videos `.mp4` (1,5 GB), `.json` (1 GB), imágenes, modelos `.pt` y archivos de Krita. Además hay imágenes de Ghibli que no se pueden publicar. El respaldo en D: (`herramientas/respaldar.ps1`) ya copia todo y nunca borra.

## Alternativas y decisión

1. Git con todo: repositorio de ~8 GB, lento, y mete referencias ajenas al historial. Descartada.
2. Excluir lo pesado con una lista negra: cualquier carpeta nueva de imágenes se colaría. Descartada.
3. **Lista blanca:** `.gitignore` ignora todo y solo deja entrar `.md`, `.py`, `.ps1`, `.csv`, `.toml`, `.yaml` y `.yml`. **Elegida.** Son unos 13 MB y no llevan claves (se revisó con una búsqueda de patrones de claves y contraseñas el 2026-12-08: ninguna).

Sin remoto: H-012 no autoriza subirlo a ningún sitio.

## Consecuencias

- Hay historial de las notas, el código y los planes, con commits que dicen qué cambió.
- `PROGRESO.md` deja de ser la bitácora que se lee de entrada: Git conserva la historia.
- Las imágenes, videos, `.json` y modelos **no** quedan en Git. Su protección sigue siendo el respaldo en D:. Git está en el mismo disco que el proyecto: sin D: no protege contra la pérdida del disco.
- `respaldar.ps1` copia también la carpeta `.git` al respaldo.
- Codex se llama con `-C` en la raíz del proyecto. Ahora que hay Git, debería encontrar y leer `AGENTS.md` [DATO NO VERIFICADO: no se probó para no gastar cuota].

## Cuándo reconsiderar

- Si un `.json` chico se vuelve importante (por ejemplo, etiquetas hechas a mano): agregar su ruta a la lista blanca.
- Si algún día se quiere un remoto: primero una decisión del usuario y revisar qué archivos contienen referencias ajenas.

## Relaciones

H-012 en `HUMAN_DECISIONS.md`.
