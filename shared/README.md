# Shared

Code and assets used by **two or more** projects. If only one project needs something, keep it in that project.

- `web/`: Leaflet 1.9.4 and the Be Vietnam Pro font. The build copies this folder to `/shared/` on the site, so a
  project page loads `../shared/leaflet.js` and `../shared/fonts.css`.
