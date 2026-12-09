export function decidirRestauracion({ remoto, local }) {
  if (!local) return 'nuevo';
  if (!local.nube || !local.nube.actualizado) return 'preguntar';

  if (local.nube.actualizado === remoto.actualizado) {
    return 'reemplazar';
  }

  return 'preguntar';
}

export function comoCopia(disenoLocal) {
  const copia = { ...disenoLocal };
  delete copia.id;
  delete copia.nube;
  return copia;
}
