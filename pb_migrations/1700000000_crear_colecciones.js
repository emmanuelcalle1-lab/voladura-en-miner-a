/// <reference path="../pb_data/types.d.ts" />

// Crea las colecciones de negocio de SOSMIN · Voladura Pro y ajusta las reglas
// de la colección `users` para permitir el registro público.
//
// Las reglas son la única barrera de seguridad: el frontend habla con la API
// REST directamente, sin servidor propio en medio.
migrate((app) => {
  const users = app.findCollectionByNameOrId("users")

  // --- users -----------------------------------------------------------------
  // Registro abierto; lectura y edición solo del propio usuario.
  users.listRule = "id = @request.auth.id"
  users.viewRule = "id = @request.auth.id"
  users.createRule = ""
  users.updateRule = "id = @request.auth.id"
  users.deleteRule = "id = @request.auth.id"
  users.manageRule = null
  app.save(users)

  const reglaPropia = "user = @request.auth.id"
  const reglaCrear = '@request.auth.id != "" && user = @request.auth.id'

  // --- minas -----------------------------------------------------------------
  app.save(new Collection({
    type: "base",
    name: "minas",
    listRule: reglaPropia,
    viewRule: reglaPropia,
    createRule: reglaCrear,
    updateRule: reglaPropia,
    deleteRule: reglaPropia,
    fields: [
      { name: "user", type: "relation", required: true, collectionId: users.id, maxSelect: 1, cascadeDelete: true },
      { name: "nombre", type: "text", required: true },
      { name: "pais", type: "text" },
      { name: "region", type: "text" },
      { name: "tipo", type: "select", maxSelect: 1, values: ["subterranea", "cielo_abierto", "mixta"] },
      { name: "mineral", type: "text" },
      { name: "capacidad_tpd", type: "number" },
      { name: "notas", type: "text" },
    ],
  }))

  // --- disenos ---------------------------------------------------------------
  const minas = app.findCollectionByNameOrId("minas")
  app.save(new Collection({
    type: "base",
    name: "disenos",
    listRule: reglaPropia,
    viewRule: reglaPropia,
    createRule: reglaCrear,
    updateRule: reglaPropia,
    deleteRule: reglaPropia,
    indexes: [
      "CREATE INDEX `idx_disenos_local_id` ON `disenos` (`local_id`)",
      "CREATE UNIQUE INDEX `idx_disenos_user_local_id` ON `disenos` (`user`, `local_id`)",
    ],
    fields: [
      { name: "user", type: "relation", required: true, collectionId: users.id, maxSelect: 1, cascadeDelete: true },
      { name: "mina", type: "relation", collectionId: minas.id, maxSelect: 1, cascadeDelete: false },
      { name: "nombre", type: "text" },
      { name: "frente", type: "text" },
      { name: "local_id", type: "text" },
      { name: "estado_json", type: "json" },
      { name: "ficha_json", type: "json" },
      { name: "config_json", type: "json" },
      { name: "version", type: "number" },
      { name: "actualizado", type: "date" },
    ],
  }))

  // --- disparos --------------------------------------------------------------
  const disenos = app.findCollectionByNameOrId("disenos")
  app.save(new Collection({
    type: "base",
    name: "disparos",
    listRule: reglaPropia,
    viewRule: reglaPropia,
    createRule: reglaCrear,
    updateRule: reglaPropia,
    deleteRule: reglaPropia,
    indexes: [
      "CREATE INDEX `idx_disparos_diseno_local_id` ON `disparos` (`diseno_local_id`)",
    ],
    fields: [
      { name: "user", type: "relation", required: true, collectionId: users.id, maxSelect: 1, cascadeDelete: true },
      { name: "mina", type: "relation", collectionId: minas.id, maxSelect: 1, cascadeDelete: false },
      { name: "diseno", type: "relation", collectionId: disenos.id, maxSelect: 1, cascadeDelete: false },
      { name: "diseno_local_id", type: "text" },
      { name: "fecha", type: "date" },
      { name: "kg_real", type: "number" },
      { name: "usd_real", type: "number" },
      { name: "avance_real", type: "number" },
      { name: "ppv_real", type: "number" },
      { name: "dist_ppv", type: "number" },
      { name: "x50_real", type: "number" },
      { name: "sobrexcavacion_real", type: "number" },
      { name: "observacion", type: "text" },
    ],
  }))

  // --- configuraciones -------------------------------------------------------
  app.save(new Collection({
    type: "base",
    name: "configuraciones",
    listRule: reglaPropia,
    viewRule: reglaPropia,
    createRule: reglaCrear,
    updateRule: reglaPropia,
    deleteRule: reglaPropia,
    indexes: [
      "CREATE UNIQUE INDEX `idx_configuraciones_user` ON `configuraciones` (`user`)",
    ],
    fields: [
      { name: "user", type: "relation", required: true, collectionId: users.id, maxSelect: 1, cascadeDelete: true },
      { name: "datos", type: "json" },
      { name: "actualizado", type: "date" },
    ],
  }))

  // --- solicitudes -----------------------------------------------------------
  // `created` se define como autodate porque PocketBase 0.40 ya no añade
  // automáticamente columnas created/updated a las colecciones base: sin este
  // campo la fecha de la solicitud quedaría vacía.
  app.save(new Collection({
    type: "base",
    name: "solicitudes",
    listRule: "user = @request.auth.id",
    viewRule: "user = @request.auth.id",
    createRule: '@request.auth.id != "" && @request.auth.verified = true && user = @request.auth.id',
    updateRule: 'user = @request.auth.id && estado = "nuevo"',
    deleteRule: "user = @request.auth.id",
    fields: [
      { name: "user", type: "relation", required: true, collectionId: users.id, maxSelect: 1, cascadeDelete: true },
      { name: "nombre", type: "text" },
      { name: "email", type: "email" },
      { name: "telefono", type: "text" },
      { name: "mina", type: "relation", collectionId: minas.id, maxSelect: 1, cascadeDelete: false },
      { name: "diseno_compartido", type: "relation", collectionId: disenos.id, maxSelect: 1, cascadeDelete: false },
      { name: "tipo", type: "select", maxSelect: 1, values: ["asesoria", "donacion", "otro"] },
      { name: "mensaje", type: "text", required: true },
      { name: "urgencia", type: "select", maxSelect: 1, values: ["baja", "media", "alta"] },
      { name: "estado", type: "select", maxSelect: 1, values: ["nuevo", "contactado", "cerrado"] },
      { name: "created", type: "autodate", onCreate: true, onUpdate: false },
    ],
  }))
}, (app) => {
  // Se borran en orden inverso para respetar las relaciones entre ellas.
  const nombres = ["solicitudes", "configuraciones", "disparos", "disenos", "minas"]
  for (let i = 0; i < nombres.length; i++) {
    try {
      app.delete(app.findCollectionByNameOrId(nombres[i]))
    } catch (err) {
      // La colecci\u00f3n ya no existe: nada que deshacer.
    }
  }

  const users = app.findCollectionByNameOrId("users")
  users.listRule = null
  users.viewRule = null
  users.createRule = null
  users.updateRule = null
  users.deleteRule = null
  users.manageRule = null
  app.save(users)
})
