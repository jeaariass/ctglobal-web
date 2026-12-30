# Página principal ctglobal.com.co en la VPS

Copia estática de la página actual (Inicio y Quiénes somos), servida por nginx. No usa WordPress, PHP ni base de datos.

## Repositorio
Crear `jeaariass/ctglobal-web`, subir esta carpeta a `main`. El workflow publica `ghcr.io/jeaariass/ctglobal-web:<commit7>`.

## Despliegue (administrador)
1. `mkdir -p /srv/stacks/ctglobal/data/legacy` y copiar `docker-compose.yml`. Puerto 8103; registrarlo en `/srv/stacks/PUERTOS.md`.
2. No crear base de datos: esta app no la usa.
3. `.env` (permisos 600) con `TAG=<commit7>`.
4. Descomprimir los geovisores antiguos en `/srv/stacks/ctglobal/data/legacy/`, cada uno en una carpeta con este nombre exacto
   (los zip no traen carpeta raíz):

   | Zip | Carpeta |
   |---|---|
   | CARMEN_DE_APICALA.zip | CARMEN_DE_APICALA |
   | SANTANDER.zip | SANTANDER |
   | VAUPES.zip | VAUPES |
   | GEOGLOBAL.zip | GEOGLOBAL |
   | RIO_SAN_EUGENIO.zip | RIO_SAN_EUGENIO |
   | geovisor-3D.zip | geovisor-3D |
   | REDISEÑO_INSTITUCIONAL_SAN_ANDRES.zip | REDISEÑO_INSTITUCIONAL_SAN_ANDRES |
   | _DOS_QUEBRADAS_ESTRATIFICACION_360.zip | DOS_QUEBRADAS_ESTRATIFICACION_360 |
   | _FUSA_ESPACIO_PUBLICO_360.zip | FUSA_ESPACIO_PUBLICO_360 |

   **Faltan datos en la descarga.** Los zip de Dosquebradas y Fusagasugá no traen su carpeta `360/`
   (`360/data` y `360/img`): unas 90.856 y 35.021 fotos según los manifiestos en vivo, cerca de 32 GB estimados.
   Copiarla completa desde el hosting viejo dentro de cada carpeta, o la vista 360 no funcionará.

   Los archivos deben poder leerse por el usuario 101 (`chmod -R a+rX`).
   No subir `geovisor.zip` ni `geovisor-usme.zip`: ya no abren en el sitio actual y el primero trae listas de inscritos.
5. `/srv/scripts/portainer-stack.sh ctglobal --pull`
6. Probar antes de tocar el dominio: sitio nginx y certificado para `ctglobal.179-236-90-2.sslip.io` -> `http://127.0.0.1:8103`.

## Cambio del dominio
1. Bajar el TTL de los registros A/AAAA de la raíz y de `www` un día antes.
2. Raíz: A -> 179.236.90.2 y borrar los AAAA del hosting viejo. `www`: apuntar también a la VPS.
3. No tocar MX, TXT ni los registros `geoserver`, `api`, `intranet`, `tramites` (otro servidor, 200.7.107.14; incluye también `geo` si existe).
4. Con el DNS ya propagado, certbot para `ctglobal.com.co` y `www.ctglobal.com.co`, y `nginx -t && systemctl reload nginx`.
   Hasta entonces el sitio https en la VPS no tendrá certificado; hacerlo en un momento de poco uso.

## Qué cambia frente al sitio actual
- El formulario "Escríbenos" abre el correo del visitante con el mensaje listo para contactenos@ctglobal.com.co; el servidor no envía correo.
- `/aulavirtual` y `/TU_MINA` redirigen (302) a sus direcciones en la VPS.
- No se copian `/shop`, `/cart`, `/checkout`, `/my-account`, `/blog-left-sidebar`, `/trades-stock-market` ni `/geovisor-demo` (restos de la plantilla).

## Volver a copiar la página
`python3 -I herramientas/snapshot.py <carpeta de _public_html> site`, solo mientras el hosting viejo siga encendido.
