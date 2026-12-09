# Obsidian / `obsidianmd` para SOSMIN

**Fecha de revisión:** 6 de diciembre de 2026  
**Alcance:** repositorios públicos de la organización oficial [`obsidianmd`](https://github.com/obsidianmd), sus README, manifiestos de paquetes y documentación oficial enlazada. No se clonó, instaló ni ejecutó software.

## Conclusión ejecutiva

Obsidian es una opción **recomendable como capa local de conocimiento y documentación técnica** para SOSMIN, no como sistema integral de gestión documental, GIS corporativo ni control de proyectos contractual. Su valor central es que las notas permanecen como archivos Markdown locales; el sitio oficial declara que los datos se guardan localmente, que el contenido es del usuario y que el uso comercial de la aplicación es gratuito ([licencia de Obsidian](https://obsidian.md/license)).

La adopción inicial debe ser deliberadamente pequeña: **un vault privado de conocimiento técnico y plantillas**, con convenciones de nombres, propiedades y revisión humana. Para trabajo de campo y proyectos con datos sensibles, no publicar ni sincronizar nada hasta definir clasificación de información, responsables y un método de respaldo. Las piezas con mayor valor son Markdown/Base, Web Clipper, JSON Canvas y, más adelante, automatización mediante el cliente Headless oficial y plantillas Knap. No es necesario instalar ni desarrollar plugins propios al inicio.

> **Límite importante:** la aplicación principal de Obsidian no es código abierto; `obsidian-releases` publica versiones y directorios, pero su README confirma expresamente que no contiene el código fuente de la aplicación. Que varios repositorios auxiliares sean MIT no convierte a Obsidian Desktop en software MIT.

## Criterio de evaluación

Se priorizó cada repositorio según utilidad directa para una consultora minera:

1. **Base de conocimiento técnico:** normas, procedimientos, memorias de cálculo, lecciones aprendidas, bibliografía y criterios de diseño.
2. **Documentación de proyectos:** expedientes, bitácoras, entregables, riesgos y trazabilidad de decisiones.
3. **Plantillas:** informes de visita, fichas de voladura, actas, revisión normativa y checklist HSE/ambiental.
4. **Publicación web:** conocimiento no confidencial, guías o material de divulgación con control explícito.
5. **Integraciones y automatización:** generación de notas, sincronización, publicación y extensiones a medida.
6. **Colaboración:** intercambio controlado de vaults, resolución de conflictos y separación entre material interno/público.

## Hallazgos: repositorios realmente útiles

| Prioridad | Recurso oficial | Qué aporta a SOSMIN | Decisión recomendada |
|---|---|---|---|
| 1 | [Obsidian (aplicación) y documentación](https://obsidian.md/license) | Notas locales, propiedad de los contenidos y uso comercial gratuito. Markdown es una base portable para procedimientos, registros de campo y conocimiento técnico. | Evaluar e implantar como **vault interno privado**; no requiere reutilizar código. |
| 1 | [`obsidian-clipper`](https://github.com/obsidianmd/obsidian-clipper) | Extensión oficial para capturar páginas y resaltados como Markdown durable, legible sin conexión. Soporta plantillas, variables y filtros según su README. | Muy útil para preservar fuentes de normativa, artículos técnicos y fichas de proveedores; crear plantilla con URL, fecha de consulta, autor, tema y estado de revisión. |
| 1 | [`obsidian-skills`](https://github.com/obsidianmd/obsidian-skills) | Instrucciones oficiales para que agentes trabajen con Markdown de Obsidian, Bases, JSON Canvas, CLI, Headless y Knap. El README indica compatibilidad con OpenCode, entre otros agentes. | Referencia útil para futuras automatizaciones con IA. **No instalar por defecto**: revisar primero alcance, permisos y el contenido de cada skill. |
| 1 | [`jsoncanvas`](https://github.com/obsidianmd/jsoncanvas) + [especificación 1.0](https://jsoncanvas.org/spec/1.0/) | Formato abierto MIT para diagramas visuales: nodos de texto, archivos, enlaces, grupos y aristas. | Útil para flujos de permisos, árboles de decisión, mapas de actores, causa-raíz y planificación de campañas. Preferirlo para diagramas de trabajo que deban conservarse junto a la documentación. |
| 2 | [`obsidian-importer`](https://github.com/obsidianmd/obsidian-importer) | Plugin oficial para convertir a Markdown datos de Airtable, Notion, Evernote, OneNote, Apple Notes, Google Keep, CSV, HTML y otros. El manifiesto actual declara compatibilidad desde Obsidian 1.13.0. | Usar **solo una vez y sobre copias/exportaciones** durante una migración aprobada. Sirve para rescatar documentación existente; no hace falta instalarlo si se inicia desde cero. |
| 2 | [Bases — documentación oficial](https://help.obsidian.md/bases/overview) y [`obsidian-maps`](https://github.com/obsidianmd/obsidian-maps) | Bases organiza notas mediante propiedades; el plugin Maps añade una vista de mapa con coordenadas, filtros y marcadores. README: usa OpenFreeMap por defecto y permite teselas personalizadas. | Base para registros de proyectos, equipos, fuentes y lecciones. Maps es interesante para inventarios públicos o datos ya autorizados, pero **no para coordenadas sensibles** sin revisar la transmisión de teselas y la política de privacidad. |
| 2 | [`knap`](https://github.com/obsidianmd/knap) | Motor/CLI MIT que convierte JSON o CSV a Markdown con variables, filtros y lógica; el README indica que interpreta un AST sin `eval` ni JavaScript arbitrario. | Fase posterior: generar fichas repetitivas (p. ej., registros de monitoreo, informes de visita y hojas de perforación) desde datos validados. No instalar hasta definir fuente de datos, validaciones y responsable. |
| 2 | [`obsidian-headless`](https://github.com/obsidianmd/obsidian-headless) | Cliente oficial para Obsidian Sync y Publish sin aplicación gráfica. Su README documenta salida JSON, sincronización continua, configuración de conflictos y publicación con `--dry-run`; exige Node >=22. | Automatización posterior, adecuada para CI o un equipo técnico. Solo tras contratar/autorizar Sync o Publish y definir secretos, respaldo, exclusiones y aprobación humana de publicación. |
| 3 | [`obsidian-api`](https://github.com/obsidianmd/obsidian-api) + [docs de desarrollo](https://docs.obsidian.md/) | Definiciones TypeScript MIT de la API. Permite a un plugin acceder a Vault, Workspace y MetadataCache; el README describe comandos, vistas y almacenamiento del plugin. | Solo si una necesidad recurrente no se resuelve con Markdown/Bases/CLI. Posible caso futuro: validación de metadatos SOSMIN o creación guiada de expedientes. |
| 3 | [`obsidian-sample-plugin`](https://github.com/obsidianmd/obsidian-sample-plugin) + [`eslint-plugin`](https://github.com/obsidianmd/eslint-plugin) | Plantilla 0BSD y reglas de lint oficiales para desarrollar plugins; manifiesto de ejemplo y ciclo de publicación claros. | Referencia para un desarrollo propio, no producto instalable. Mantener cualquier plugin privado con revisión de seguridad, pruebas y licencia de dependencias. |
| 3 | [`obsidian-releases`](https://github.com/obsidianmd/obsidian-releases) | Directorio oficial de plugins y temas comunitarios y publicación de versiones. El README explica cómo se descargan archivos de plugins desde sus releases. | Usarlo como **catálogo**, no como lista de software aprobado. Cada plugin comunitario añade código de terceros al vault y debe pasar una evaluación individual. |

### Aplicación por necesidad de SOSMIN

#### 1. Base de conocimiento técnico — **sí, caso principal**

Usar archivos Markdown por tema y una taxonomía mínima para:

- geotecnia, perforación y voladura;
- vibraciones, fragmentación y control de calidad;
- sostenibilidad, ambiente, seguridad y relacionamiento comunitario;
- normativa ecuatoriana, métodos, fuentes y vigencias;
- lecciones aprendidas, decisiones y bibliografía.

Cada nota técnica debe tener propiedades consistentes: `tipo`, `tema`, `estado_revision`, `responsable`, `fecha_revision`, `fuente`, `jurisdiccion`, `confidencialidad` y, cuando corresponda, `vigencia_hasta`. Bases puede servir para consultar estas propiedades. Web Clipper debe guardar la URL y fecha de acceso; el recorte **no sustituye** la fuente primaria ni prueba que una norma siga vigente.

#### 2. Documentación de proyectos — **sí, con límites**

Un vault puede alojar el contexto y la trazabilidad técnica de cada proyecto: alcance, bitácoras, minutas, hitos, riesgos, entregables y decisiones. Es apropiado para documentos vivos en Markdown y enlaces a archivos técnicos almacenados en un repositorio corporativo autorizado.

No debe sustituir por sí solo: repositorio contractual, control de versiones formal de planos/modelos, firma electrónica, gestión de permisos, base de datos de muestras, QGIS/PostGIS, ni el sistema de gestión HSE. Los documentos con datos de clientes, coordenadas de infraestructura crítica, explosivos, voladuras o información personal requieren una clasificación previa y controles de acceso externos a una simple carpeta local.

#### 3. Plantillas — **sí, empezar manual y evolucionar**

Empezar con plantillas Markdown nativas y revisadas por el responsable técnico:

- ficha de proyecto;
- nota de visita/campo;
- minuta y decisión técnica;
- ficha de fuente normativa o bibliográfica;
- lección aprendida;
- checklist previo y posterior de voladura;
- informe de vibraciones/fragmentación con vínculos a datos y anexos.

Knap puede generar lotes desde CSV/JSON más adelante. El beneficio es consistencia, no reemplazar el cálculo, la revisión profesional ni la aprobación de un informe.

#### 4. Publicación web — **posible, pero no en la primera fase**

El README de `obsidian-headless` documenta publicación selectiva: respeta el frontmatter `publish: true/false`, inclusiones/exclusiones y ofrece `--dry-run`. Esto permitiría separar una carpeta de divulgación (por ejemplo, guías de sostenibilidad o material técnico aprobado) del vault interno.

Riesgo principal: una configuración incorrecta puede exponer notas, adjuntos, enlaces o metadatos internos. No utilizar Obsidian Publish para material de cliente ni publicar desde el vault de producción hasta probar una réplica sin información sensible. Definir un vault/carpeta de publicación aislado, revisión editorial y aprobación explícita por archivo.

#### 5. Integraciones/API y automatización — **viables, fase posterior**

- **Agentes/IA:** `obsidian-skills` ofrece instrucciones para formatos y herramientas de Obsidian; es útil para que OpenCode produzca notas o plantillas compatibles. Los agentes deben trabajar solo en rutas aprobadas y no clasificar como hechos conclusiones no verificadas.
- **Automatización de plantillas:** Knap puede procesar datos CSV/JSON a Markdown. Conviene validarlos antes de generar archivos masivos.
- **Sincronización/publicación automatizadas:** Headless ofrece comandos con salida JSON, modos de sincronización, conflicto y `--dry-run`. Adecuado para una automatización auditada, no para empezar.
- **Plugin propio:** API + plantilla de plugin. Debe ser última opción porque un plugin tiene acceso a datos del vault y amplía la superficie de ataque.

#### 6. Colaboración — **sí, con gobernanza; no asumir que es coautoría empresarial completa**

La documentación oficial de Headless confirma vaults remotos compartidos y sincronización continua. Aun así, SOSMIN debe establecer antes: dueño del vault, roles de edición, convención de conflictos, respaldo probado, directorios excluidos, proceso de baja de personal y clasificación de información.

Para comenzar, conviene colaboración asíncrona sobre un vault pequeño y no crítico. Usar enlaces, historial de cambios y revisión por responsable; no depender de sincronización como único respaldo. Si se adopta Sync, preferir cifrado de extremo a extremo si el modelo de riesgo y la administración de la contraseña lo permiten; el README de Headless documenta las modalidades `standard` y `end-to-end`.

## Licencias, propiedad intelectual y riesgos de terceros

### Aplicación y servicios de Obsidian

- **Obsidian Desktop:** gratuito también para uso comercial, pero **propietario**, no open source. La web oficial indica que los datos se guardan localmente y el contenido creado es propiedad del usuario; también remite a términos y política de privacidad vinculantes. Revisar [Terms](https://obsidian.md/terms), [Privacy](https://obsidian.md/privacy) y [Security](https://obsidian.md/security) antes de usar Sync/Publish.
- **Sync y Publish:** son servicios con cuenta y tratamiento de datos. Para material confidencial, validar región, condiciones contractuales, cifrado, gestión de credenciales y la aprobación del cliente antes de activarlos.

### Repositorios y código reutilizable

| Recurso | Licencia observada | Implicación práctica |
|---|---|---|
| `obsidian-skills`, `obsidian-clipper`, `obsidian-importer`, `jsoncanvas`, `knap`, `obsidian-api`, `obsidian-maps`, `eslint-plugin` | MIT | Permite uso, modificación y redistribución, conservando aviso de copyright y licencia. MIT no da garantía ni transfiere responsabilidad por seguridad. |
| `obsidian-sample-plugin`, `obsidian-sample-theme` | 0BSD | Permisiva; útil como referencia. Aun así, inventariar dependencias si se convierte en producto interno. |
| `obsidian-headless` | `UNLICENSED` en su `package.json` | **No reutilizar, copiar, modificar ni redistribuir su código** sin permiso/licencia específica. El paquete puede evaluarse/usar según los términos de Obsidian, pero no debe tratarse como open source. |
| `obsidian-releases`, `obsidian-help`, `obsidian-translations` | Sin licencia explícita en la metadata de GitHub revisada | Consultar cada archivo y términos antes de reutilizar textos/código. No asumir permiso de copia o redistribución solo porque sea público. |
| `pele`, `obsidian-developer-docs` | `NOASSERTION` / licencia no determinada por metadata | No reutilizar código hasta encontrar y validar una licencia aplicable. `pele` no es necesario para el plan mínimo. |

### Riesgos operativos que deben controlarse

1. **Datos sensibles:** los vaults son carpetas; su seguridad depende también de disco, copias, servicio de sync y permisos del sistema. Cifrar el dispositivo y no guardar secretos en notas planas.
2. **Plugins de la comunidad:** el directorio oficial distribuye plugins de terceros desde sus releases. No habilitar plugins por popularidad: revisar autor, repositorio, licencia, permisos, mantenimiento y dependencias; probarlos en un vault de prueba.
3. **Captura web:** Web Clipper conserva contenido de terceros. Respetar derechos de autor, licencias de uso, bases de datos y confidencialidad. Guardar extractos, metadatos y enlace; no redistribuir material protegido sin autorización.
4. **Mapas:** `obsidian-maps` usa teselas de OpenFreeMap por defecto. Coordenadas y solicitudes a proveedores de teselas pueden revelar contexto espacial. Para ubicaciones sensibles, no usar teselas públicas sin evaluación; considerar datos generalizados o un servicio aprobado.
5. **Automatización/IA:** validar las notas generadas y limitar el acceso del agente a directorios permitidos. Nunca usar automatización para publicar con `--yes` sin revisión humana y un entorno de prueba.
6. **Conflictos y trazabilidad:** una sincronización mal configurada puede generar conflictos o revertir cambios; Headless ofrece estrategias y modos, pero se necesita política de operación y backups versionados.

## Qué **no** conviene instalar o adoptar ahora

| Recurso | Razón |
|---|---|
| Plugins comunitarios del directorio `obsidian-releases` | No se evaluaron individualmente; son código de terceros con riesgo de acceso al vault. Aprobar solo los que resuelvan una necesidad concreta tras revisión. |
| `obsidian-headless` | Potente para Sync/Publish, pero añade cuenta, credenciales, automatización y un paquete marcado `UNLICENSED`. Posponer hasta tener caso de uso, servicio autorizado y procedimiento de seguridad. |
| `obsidian-importer` | No aporta valor si el vault empieza vacío. Instalarlo solo como herramienta de migración puntual sobre copias. |
| `obsidian-api`, `obsidian-sample-plugin`, `eslint-plugin`, `obsidian-developer-docs` | Son herramientas para desarrollar plugins, no para documentar proyectos. No crear software propio sin una necesidad repetida, criterios de aceptación y mantenimiento asignado. |
| `obsidian-sample-theme`, `stylelint-config`, `obsidian-workflows` | Material de desarrollo/tema, no resuelve una necesidad operativa de SOSMIN. |
| `obsidian-translations`, `wordgard`, `pdfjs`, `pele` | Internos, auxiliares o no aplicables al objetivo. En particular, `pele` tiene licencia no determinada en la metadata revisada. |
| `obsidian-maps` | Posponer salvo que exista un inventario georreferenciado no sensible y se haya aprobado el tratamiento de teselas/ubicaciones. No es sustituto de QGIS. |

## Propuesta mínima de adopción (piloto sin instalación adicional)

### Objetivo del piloto

En cuatro semanas, validar que SOSMIN puede encontrar, revisar y reutilizar conocimiento técnico de forma más consistente, sin exponer información de clientes ni depender de automatizaciones.

### Alcance

1. Crear un único vault privado: `SOSMIN-Conocimiento-Tecnico`.
2. Incorporar inicialmente solo información no confidencial: 15–30 fuentes/notes sobre voladura, vibraciones, sostenibilidad y normativa pública.
3. Crear cinco plantillas Markdown: fuente técnica, procedimiento, lección aprendida, minuta/decisión y ficha de proyecto.
4. Usar propiedades obligatorias: `tipo`, `estado_revision`, `responsable`, `fecha_revision`, `fuente`, `confidencialidad`.
5. Mantener adjuntos pesados, bases GIS, datos de instrumentación y archivos de clientes fuera del vault; enlazarlos solo si están en repositorios corporativos autorizados.
6. Designar un responsable técnico por área y una revisión semanal de nuevas notas/fuentes.

### Reglas iniciales

- **Sin Sync, Publish, Headless, plugins comunitarios ni IA con acceso al vault** durante el piloto, salvo aprobación expresa posterior.
- Respaldo local probado y copia en un repositorio corporativo autorizado; no depender de una sola carpeta ni de una sola persona.
- Clasificación: `público`, `interno`, `confidencial-cliente`, `restringido`. El piloto solo admite `público` e `interno` no sensible.
- Toda nota normativa debe incluir fuente primaria, fecha de consulta y responsable de vigencia.
- Toda recomendación técnica debe identificar su autor, datos de soporte, límites y revisión profesional.

### Criterios para pasar a fase 2

Tras el piloto, medir: tiempo de búsqueda, porcentaje de notas con metadatos completos, fuentes verificables, duplicados y aceptación del equipo. Solo si se cumplen, evaluar en este orden: (1) Web Clipper oficial con plantilla aprobada; (2) Bases; (3) un vault separado de publicación; (4) Knap/Headless para automatización auditada; (5) Maps o plugin propio ante un caso de negocio documentado.

## Inventario de repositorios revisados y clasificación

La [página oficial de la organización](https://github.com/obsidianmd) y su [API pública de repositorios](https://api.github.com/orgs/obsidianmd/repos?type=public&per_page=100) muestran 21 repositorios públicos en la revisión. Clasificación orientada a SOSMIN:

- **Adoptar/evaluar funcionalmente:** `obsidian-clipper`, `obsidian-skills`, `jsoncanvas`, `obsidian-importer`, `obsidian-maps`, `knap`, `obsidian-headless` (solo posterior y bajo controles).
- **Referencia de desarrollo, no instalación:** `obsidian-api`, `obsidian-sample-plugin`, `eslint-plugin`, `obsidian-sample-theme`, `stylelint-config`, `obsidian-workflows`, `obsidian-developer-docs`.
- **Infraestructura, directorio, documentación o traducción:** `obsidian-releases`, `obsidian-help`, `obsidian-translations`.
- **No aplicables o no priorizados:** `wordgard`, `pdfjs`, `pele`, más los repositorios de tema/documentación de desarrollo anteriores para el uso operativo inicial.

## Fuentes primarias

### Organización y repositorios

- [Organización oficial Obsidian en GitHub](https://github.com/obsidianmd)
- [API oficial de GitHub: repositorios públicos de `obsidianmd`](https://api.github.com/orgs/obsidianmd/repos?type=public&per_page=100)
- [`obsidian-releases` — README](https://github.com/obsidianmd/obsidian-releases/blob/master/README.md)
- [`obsidian-clipper` — README](https://github.com/obsidianmd/obsidian-clipper/blob/main/README.md) y [`package.json`](https://github.com/obsidianmd/obsidian-clipper/blob/main/package.json)
- [`obsidian-skills` — README](https://github.com/obsidianmd/obsidian-skills/blob/main/README.md) y [LICENSE](https://github.com/obsidianmd/obsidian-skills/blob/main/LICENSE)
- [`jsoncanvas` — repositorio](https://github.com/obsidianmd/jsoncanvas) y [LICENSE](https://github.com/obsidianmd/jsoncanvas/blob/main/LICENSE)
- [`obsidian-importer` — README](https://github.com/obsidianmd/obsidian-importer/blob/master/README.md), [manifest](https://github.com/obsidianmd/obsidian-importer/blob/master/manifest.json) y [LICENSE](https://github.com/obsidianmd/obsidian-importer/blob/master/LICENSE)
- [`obsidian-maps` — README](https://github.com/obsidianmd/obsidian-maps/blob/master/README.md), [manifest](https://github.com/obsidianmd/obsidian-maps/blob/master/manifest.json), [`package.json`](https://github.com/obsidianmd/obsidian-maps/blob/master/package.json) y [LICENSE](https://github.com/obsidianmd/obsidian-maps/blob/master/LICENSE)
- [`knap` — README](https://github.com/obsidianmd/knap/blob/main/README.md), [`package.json`](https://github.com/obsidianmd/knap/blob/main/package.json) y [LICENSE](https://github.com/obsidianmd/knap/blob/main/LICENSE)
- [`obsidian-headless` — README](https://github.com/obsidianmd/obsidian-headless/blob/master/README.md) y [`package.json` (licencia `UNLICENSED`)](https://github.com/obsidianmd/obsidian-headless/blob/master/package.json)
- [`obsidian-api` — README](https://github.com/obsidianmd/obsidian-api/blob/master/README.md) y [`package.json` MIT](https://github.com/obsidianmd/obsidian-api/blob/master/package.json)
- [`obsidian-sample-plugin` — README](https://github.com/obsidianmd/obsidian-sample-plugin/blob/main/README.md) y [manifiesto](https://github.com/obsidianmd/obsidian-sample-plugin/blob/main/manifest.json)

### Documentación y condiciones oficiales

- [Licencia/uso comercial y datos locales de Obsidian](https://obsidian.md/license)
- [Términos de servicio](https://obsidian.md/terms), [privacidad](https://obsidian.md/privacy) y [seguridad](https://obsidian.md/security)
- [Documentación oficial de Bases](https://help.obsidian.md/bases/overview) y [vista Map](https://obsidian.md/help/bases/views/map)
- [Documentación oficial de Web Clipper](https://help.obsidian.md/web-clipper)
- [Documentación oficial de CLI](https://help.obsidian.md/cli) y [Headless](https://help.obsidian.md/headless)
- [Especificación oficial JSON Canvas 1.0](https://jsoncanvas.org/spec/1.0/)
- [Documentación oficial para desarrolladores/plugins](https://docs.obsidian.md/)

