const K_SESION = 'sosmin.sesion';

export class ErrorNube extends Error {
  constructor(mensaje, estado = 0, datos = null) {
    super(mensaje);
    this.name = 'ErrorNube';
    this.estado = estado;
    this.datos = datos;
  }
}

function traducirError(estado, cuerpo) {
  if (estado === 400) return 'Revisa los datos: hay un campo inválido.';
  if (estado === 401) return 'Tu sesión caducó. Vuelve a iniciar sesión.';
  if (estado === 403) return 'No tienes permiso para esta acción.';
  if (estado === 404) return 'No se encontró en el servidor.';
  if (estado >= 500) return 'Error en el servidor. Inténtalo más tarde.';
  return cuerpo?.message || `Error del servidor (código ${estado}).`;
}

export function crearNube({ baseUrl = '', almacenSesion = localStorage, fetchImpl = fetch } = {}) {
  function sesionActual() {
    try {
      const raw = almacenSesion.getItem(K_SESION);
      if (!raw) return null;
      const s = JSON.parse(raw);
      if (!s || !s.token || !s.usuario) return null;
      return s;
    } catch {
      return null;
    }
  }

  function guardarSesion(token, usuario) {
    almacenSesion.setItem(K_SESION, JSON.stringify({ token, usuario, guardado: new Date().toISOString() }));
  }

  function salir() {
    almacenSesion.removeItem(K_SESION);
  }

  async function peticion(url, opciones = {}) {
    const ses = sesionActual();
    const headers = {
      'Content-Type': 'application/json',
      ...(opciones.headers || {})
    };
    if (ses?.token) {
      headers['Authorization'] = `Bearer ${ses.token}`;
    }

    let resp;
    try {
      resp = await fetchImpl(`${baseUrl}${url}`, {
        ...opciones,
        headers
      });
    } catch {
      throw new ErrorNube('No hay conexión con el servidor. Tu trabajo local está a salvo.', 0);
    }

    let data = {};
    const text = await resp.text();
    try {
      data = text ? JSON.parse(text) : {};
    } catch {
      data = { message: text };
    }

    if (!resp.ok) {
      throw new ErrorNube(traducirError(resp.status, data), resp.status, data);
    }

    return data;
  }

  async function entrar({ email, password }) {
    const res = await peticion('/api/collections/users/auth-with-password', {
      method: 'POST',
      body: JSON.stringify({ identity: email, password })
    });
    guardarSesion(res.token, res.record);
    return res.record;
  }

  async function registrar(datos) {
    const res = await peticion('/api/collections/users/records', {
      method: 'POST',
      body: JSON.stringify(datos)
    });
    // Iniciar sesión automáticamente tras registro
    await entrar({ email: datos.email, password: datos.password });
    return res;
  }

  async function recuperar(email) {
    return await peticion('/api/collections/users/request-password-reset', {
      method: 'POST',
      body: JSON.stringify({ email })
    });
  }

  async function perfil() {
    const ses = sesionActual();
    if (!ses) throw new ErrorNube('No hay sesión activa.', 401);
    const res = await peticion(`/api/collections/users/records/${ses.usuario.id}`);
    return res;
  }

  async function actualizarPerfil(datos) {
    const ses = sesionActual();
    if (!ses) throw new ErrorNube('No hay sesión activa.', 401);
    const res = await peticion(`/api/collections/users/records/${ses.usuario.id}`, {
      method: 'PATCH',
      body: JSON.stringify(datos)
    });
    guardarSesion(ses.token, res);
    return res;
  }

  async function borrarCuenta() {
    const ses = sesionActual();
    if (!ses) throw new ErrorNube('No hay sesión activa.', 401);
    await peticion(`/api/collections/users/records/${ses.usuario.id}`, {
      method: 'DELETE'
    });
    salir();
  }

  async function listar(coleccion, { filtro = '', sort = '-created', pagina = 1, porPagina = 50 } = {}) {
    const params = new URLSearchParams({
      filter: filtro,
      sort,
      page: String(pagina),
      perPage: String(porPagina)
    });
    const res = await peticion(`/api/collections/${encodeURIComponent(coleccion)}/records?${params.toString()}`);
    return res.items || [];
  }

  async function crear(coleccion, datos) {
    const ses = sesionActual();
    if (!ses) throw new ErrorNube('No hay sesión activa.', 401);
    const payload = { ...datos, user: ses.usuario.id };
    return await peticion(`/api/collections/${encodeURIComponent(coleccion)}/records`, {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }

  async function actualizar(coleccion, id, datos) {
    return await peticion(`/api/collections/${encodeURIComponent(coleccion)}/records/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: JSON.stringify(datos)
    });
  }

  async function eliminar(coleccion, id) {
    return await peticion(`/api/collections/${encodeURIComponent(coleccion)}/records/${encodeURIComponent(id)}`, {
      method: 'DELETE'
    });
  }

  return {
    sesionActual,
    entrar,
    registrar,
    salir,
    recuperar,
    perfil,
    actualizarPerfil,
    borrarCuenta,
    listar,
    crear,
    actualizar,
    eliminar
  };
}
