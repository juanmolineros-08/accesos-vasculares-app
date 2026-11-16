import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import 'alerta_model.dart';

/// Base de datos local: guarda el resultado final, el resumen de hallazgos y
/// el comentario. Las respuestas individuales del checklist nunca se guardan.
class AlertaDatabase {
  AlertaDatabase._();

  static final AlertaDatabase instance = AlertaDatabase._();
  static const String _nombreBaseDatos = 'accesos_vasculares.db';
  static const String _tabla = 'alertas';
  static const int _version = 3;

  Database? _database;

  Future<Database> get database async {
    if (_database != null) return _database!;
    final directorio = await getDatabasesPath();
    final ruta = p.join(directorio, _nombreBaseDatos);
    _database = await openDatabase(
      ruta,
      version: _version,
      onCreate: (db, version) => _crearTabla(db),
      onUpgrade: (db, oldVersion, newVersion) async {
        if (oldVersion < 2) {
          // La versión anterior almacenaba resultados seleccionados manualmente
          // para pruebas. Se conservan, pero se marcan como prueba y nunca se
          // reenvían accidentalmente como alertas clínicas reales.
          await db.execute('''
            CREATE TABLE alertas_nueva (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              codigo_qr TEXT NOT NULL,
              nivel TEXT NOT NULL,
              fecha_hora_atencion_utc TEXT NOT NULL,
              comentario TEXT NOT NULL DEFAULT '',
              es_prueba INTEGER NOT NULL DEFAULT 1,
              estado_sincronizacion TEXT NOT NULL DEFAULT 'PENDIENTE',
              intentos_sincronizacion INTEGER NOT NULL DEFAULT 0,
              ultimo_error_sincronizacion TEXT
            )
          ''');
          await db.execute('''
            INSERT INTO alertas_nueva (
              id, codigo_qr, nivel, fecha_hora_atencion_utc, comentario,
              es_prueba, estado_sincronizacion, intentos_sincronizacion,
              ultimo_error_sincronizacion
            )
            SELECT id, codigo_qr, nivel, fecha_hora_atencion_utc, '', 1,
                   estado_sincronizacion, intentos_sincronizacion,
                   ultimo_error_sincronizacion
            FROM $_tabla
          ''');
          await db.execute('DROP TABLE $_tabla');
          await db.execute('ALTER TABLE alertas_nueva RENAME TO $_tabla');
          await _crearIndices(db);
        }

        if (oldVersion < 3) {
          // Agrega el resumen local sin borrar los registros existentes.
          // Las alertas antiguas quedan con el resumen vacío.
          await db.execute(
            "ALTER TABLE $_tabla ADD COLUMN resumen_checklist "
            "TEXT NOT NULL DEFAULT ''",
          );
        }
      },
    );
    return _database!;
  }

  Future<void> _crearTabla(DatabaseExecutor db) async {
    await db.execute('''
      CREATE TABLE $_tabla (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_qr TEXT NOT NULL,
        nivel TEXT NOT NULL,
        fecha_hora_atencion_utc TEXT NOT NULL,
        comentario TEXT NOT NULL DEFAULT '',
        resumen_checklist TEXT NOT NULL DEFAULT '',
        es_prueba INTEGER NOT NULL DEFAULT 0,
        estado_sincronizacion TEXT NOT NULL DEFAULT 'PENDIENTE',
        intentos_sincronizacion INTEGER NOT NULL DEFAULT 0,
        ultimo_error_sincronizacion TEXT
      )
    ''');
    await _crearIndices(db);
  }

  Future<void> _crearIndices(DatabaseExecutor db) async {
    await db.execute(
      'CREATE INDEX IF NOT EXISTS idx_alertas_estado '
      'ON $_tabla (estado_sincronizacion)',
    );
    await db.execute(
      'CREATE INDEX IF NOT EXISTS idx_alertas_fecha '
      'ON $_tabla (fecha_hora_atencion_utc)',
    );
  }

  Future<int> guardarAlerta(AlertaRegistro alerta) async {
    final db = await database;
    return db.insert(_tabla, alerta.toDatabaseMap());
  }

  Future<List<AlertaRegistro>> obtenerTodasLasAlertas() async {
    final db = await database;
    final filas = await db.query(
      _tabla,
      orderBy: 'fecha_hora_atencion_utc DESC, id DESC',
    );
    return filas.map(AlertaRegistro.fromDatabaseMap).toList();
  }

  /// Devuelve solo alertas clínicas reales pendientes. Las pruebas se excluyen.
  Future<List<AlertaRegistro>> obtenerPendientesDeSincronizacion() async {
    final db = await database;
    final filas = await db.query(
      _tabla,
      where: 'es_prueba = ? AND estado_sincronizacion != ?',
      whereArgs: [0, EstadoSincronizacion.sincronizada],
      orderBy: 'fecha_hora_atencion_utc ASC, id ASC',
    );
    return filas.map(AlertaRegistro.fromDatabaseMap).toList();
  }

  Future<int> contarPendientesDeSincronizacion() async {
    final db = await database;
    final resultado = await db.rawQuery(
      'SELECT COUNT(*) AS total FROM $_tabla '
      'WHERE es_prueba = ? AND estado_sincronizacion != ?',
      [0, EstadoSincronizacion.sincronizada],
    );
    return Sqflite.firstIntValue(resultado) ?? 0;
  }

  Future<void> marcarComoSincronizada(int id) async {
    final db = await database;
    await db.update(
      _tabla,
      {
        'estado_sincronizacion': EstadoSincronizacion.sincronizada,
        'ultimo_error_sincronizacion': null,
      },
      where: 'id = ? AND es_prueba = 0',
      whereArgs: [id],
    );
  }

  Future<void> registrarErrorDeSincronizacion(
    int id,
    String mensaje,
  ) async {
    final db = await database;
    await db.transaction((txn) async {
      final filas = await txn.query(
        _tabla,
        columns: ['intentos_sincronizacion'],
        where: 'id = ? AND es_prueba = 0',
        whereArgs: [id],
        limit: 1,
      );
      if (filas.isEmpty) return;
      final intentos =
          (filas.first['intentos_sincronizacion'] as int? ?? 0) + 1;
      await txn.update(
        _tabla,
        {
          'estado_sincronizacion': EstadoSincronizacion.error,
          'intentos_sincronizacion': intentos,
          'ultimo_error_sincronizacion': mensaje,
        },
        where: 'id = ? AND es_prueba = 0',
        whereArgs: [id],
      );
    });
  }
}
