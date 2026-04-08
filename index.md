import React, { useState, useMemo } from 'react';
import { 
  Search, AlertTriangle, CheckCircle, Clock, 
  Settings, Activity, Filter, Box
} from 'lucide-react';

// --- DATOS SIMULADOS BASADOS EN TUS ARCHIVOS CSV ---
const baseData = [
  { id: 1, codigo: "Nº30 PL", descripcion: "PESA CALIBRADA 13g", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2027-07-30", ubicacion: "Laboratorio" },
  { id: 2, codigo: "Nº31 PL", descripcion: "PESA CALIBRADA 26g", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2027-08-15", ubicacion: "Laboratorio" },
  { id: 3, codigo: "Nº 754 BUTT", descripcion: "TERMO BUTTON DE -40 a 85", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2026-04-15", ubicacion: "Camara precamara" }, // Vence pronto
  { id: 4, codigo: "Nº 755 BUTT", descripcion: "TERMO BUTTON DE -40 a 85", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2026-03-10", ubicacion: "Camara posterior" }, // Vencido
  { id: 5, codigo: "Nº 600 BUTT", descripcion: "TERMO BUTTON DE -40 a 85", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2026-05-01", ubicacion: "Freezer Nº1" }, // Vence pronto
  { id: 6, codigo: "Nº 16 PAP", descripcion: "PINZA AMPEROMÉTRICA", clasificacion: "Indicativo", estado: "Fuera de servicio", vencimiento: "-", ubicacion: "Mantenimiento" },
  { id: 7, codigo: "Nº 930 PC", descripcion: "PROBETA x 1000ml Vidrio", clasificacion: "Indicativo", estado: "Dado de baja", vencimiento: "-", ubicacion: "Depósito" },
  { id: 8, codigo: "Nº 834 BUTT", descripcion: "TERMO BUTTON DE -40 a 85", clasificacion: "Critico", estado: "Calibrado/Aprobado", vencimiento: "2026-10-20", ubicacion: "Freezer 159" },
  { id: 9, codigo: "Nº 731 TP", descripcion: "Timer digital ciclo XT546", clasificacion: "Indicativo", estado: "Dado de baja", vencimiento: "-", ubicacion: "Reactor a vapor" },
  { id: 10, codigo: "Nº 962 BP", descripcion: "BALANZA ANALÍTICA", clasificacion: "Significativo", estado: "Calibrado/Aprobado", vencimiento: "2026-11-30", ubicacion: "Laboratorio Central" },
];

export default function Dashboard() {
  const [searchTerm, setSearchTerm] = useState('');
  const [filter, setFilter] = useState('Todos');

  // Lógica de fechas
  const today = new Date();
  const thirtyDaysFromNow = new Date();
  thirtyDaysFromNow.setDate(today.getDate() + 30);

  // Procesar datos y calcular estados dinámicos
  const processedData = useMemo(() => {
    return baseData.map(item => {
      let calcStatus = item.estado;
      let alertLevel = 'normal'; // normal, warning, danger

      if (item.estado === 'Calibrado/Aprobado' && item.vencimiento !== '-') {
        const expDate = new Date(item.vencimiento);
        if (expDate < today) {
          calcStatus = 'Vencido';
          alertLevel = 'danger';
        } else if (expDate <= thirtyDaysFromNow) {
          calcStatus = 'Vence pronto';
          alertLevel = 'warning';
        }
      } else if (item.estado === 'Fuera de servicio' || item.estado === 'Dado de baja') {
        alertLevel = 'offline';
      }

      return { ...item, calcStatus, alertLevel };
    });
  }, [today, thirtyDaysFromNow]);

  // KPIs
  const totalEquipos = processedData.length;
  const equiposCriticos = processedData.filter(d => d.clasificacion === 'Critico').length;
  const alertasVencimiento = processedData.filter(d => d.alertLevel === 'danger' || d.alertLevel === 'warning').length;
  const equiposInactivos = processedData.filter(d => d.estado === 'Fuera de servicio' || d.estado === 'Dado de baja').length;

  // Filtrado para la tabla
  const filteredData = useMemo(() => {
    return processedData.filter(item => {
      // 1. Filtro por botones de estado
      let statusMatch = true;
      if (filter === 'Alertas') statusMatch = (item.alertLevel === 'danger' || item.alertLevel === 'warning');
      if (filter === 'Inactivos') statusMatch = (item.alertLevel === 'offline');
      if (filter === 'Activos') statusMatch = (item.alertLevel === 'normal');

      // 2. Filtro por buscador de texto (Código o Descripción)
      const searchMatch = 
        item.codigo.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.descripcion.toLowerCase().includes(searchTerm.toLowerCase()) ||
        item.ubicacion.toLowerCase().includes(searchTerm.toLowerCase());

      return statusMatch && searchMatch;
    });
  }, [processedData, searchTerm, filter]);

  // Funciones auxiliares de UI
  const getStatusColor = (alertLevel) => {
    switch(alertLevel) {
      case 'danger': return 'bg-red-100 text-red-800 border-red-200';
      case 'warning': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'normal': return 'bg-green-100 text-green-800 border-green-200';
      case 'offline': return 'bg-gray-100 text-gray-800 border-gray-200';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 p-6 font-sans text-slate-800">
      
      {/* Header */}
      <div className="mb-8 flex flex-col md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 flex items-center gap-2">
            <Activity className="text-blue-600" />
            Control de Calibraciones
          </h1>
          <p className="text-slate-500 mt-1">Gestión de Medios de Control y Cronograma</p>
        </div>
        <div className="mt-4 md:mt-0 bg-white px-4 py-2 rounded-lg shadow-sm border border-slate-200 text-sm font-medium text-slate-600 flex items-center gap-2">
          <Clock size={16} />
          {today.toLocaleDateString('es-AR', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center gap-4 hover:shadow-md transition-shadow cursor-pointer" onClick={() => setFilter('Todos')}>
          <div className="p-3 bg-blue-100 text-blue-600 rounded-lg">
            <Box size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Total Inventario</p>
            <p className="text-2xl font-bold text-slate-800">{totalEquipos}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center gap-4 hover:shadow-md transition-shadow cursor-pointer" onClick={() => setFilter('Todos')}>
          <div className="p-3 bg-indigo-100 text-indigo-600 rounded-lg">
            <Settings size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Equipos Críticos</p>
            <p className="text-2xl font-bold text-slate-800">{equiposCriticos}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center gap-4 hover:shadow-md transition-shadow cursor-pointer" onClick={() => setFilter('Alertas')}>
          <div className="p-3 bg-orange-100 text-orange-600 rounded-lg">
            <AlertTriangle size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Requieren Atención</p>
            <p className="text-2xl font-bold text-orange-600">{alertasVencimiento}</p>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center gap-4 hover:shadow-md transition-shadow cursor-pointer" onClick={() => setFilter('Inactivos')}>
          <div className="p-3 bg-slate-100 text-slate-600 rounded-lg">
            <Settings size={24} />
          </div>
          <div>
            <p className="text-sm text-slate-500 font-medium">Bajas / Inactivos</p>
            <p className="text-2xl font-bold text-slate-800">{equiposInactivos}</p>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        
        {/* Toolbar (Buscador y Filtros) */}
        <div className="p-4 border-b border-slate-200 bg-slate-50 flex flex-col md:flex-row md:items-center justify-between gap-4">
          
          {/* Buscador Integrado */}
          <div className="relative w-full md:w-96">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <Search size={18} className="text-slate-400" />
            </div>
            <input
              type="text"
              placeholder="Buscar por código, descripción o ubicación..."
              className="pl-10 pr-4 py-2 w-full border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          {/* Botones de Filtro */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-sm text-slate-500 flex items-center gap-1 mr-2">
              <Filter size={16} /> Vista:
            </span>
            {['Todos', 'Activos', 'Alertas', 'Inactivos'].map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`px-3 py-1.5 text-sm font-medium rounded-md transition-colors ${
                  filter === f 
                    ? 'bg-blue-600 text-white shadow-sm' 
                    : 'bg-white text-slate-600 border border-slate-300 hover:bg-slate-50'
                }`}
              >
                {f}
              </button>
            ))}
          </div>
        </div>

        {/* Tabla de Datos */}
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-slate-100 border-b border-slate-200 text-slate-600 text-sm">
                <th className="p-4 font-semibold">Código</th>
                <th className="p-4 font-semibold">Descripción</th>
                <th className="p-4 font-semibold">Clasificación</th>
                <th className="p-4 font-semibold">Ubicación</th>
                <th className="p-4 font-semibold">Vencimiento</th>
                <th className="p-4 font-semibold">Estado</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredData.length > 0 ? (
                filteredData.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50 transition-colors">
                    <td className="p-4 font-medium text-slate-900 whitespace-nowrap">{item.codigo}</td>
                    <td className="p-4 text-slate-600">{item.descripcion}</td>
                    <td className="p-4">
                      <span className={`px-2 py-1 text-xs font-semibold rounded-full ${
                        item.clasificacion === 'Critico' ? 'bg-purple-100 text-purple-800' : 'bg-slate-100 text-slate-700'
                      }`}>
                        {item.clasificacion}
                      </span>
                    </td>
                    <td className="p-4 text-slate-600 text-sm">{item.ubicacion}</td>
                    <td className="p-4 text-slate-600 text-sm font-medium">
                      {item.vencimiento !== '-' ? new Date(item.vencimiento).toLocaleDateString('es-AR') : '-'}
                    </td>
                    <td className="p-4">
                      <span className={`px-3 py-1 text-xs font-semibold rounded-full border flex items-center w-max gap-1.5 ${getStatusColor(item.alertLevel)}`}>
                        {item.alertLevel === 'danger' && <AlertTriangle size={12} />}
                        {item.alertLevel === 'warning' && <Clock size={12} />}
                        {item.alertLevel === 'normal' && <CheckCircle size={12} />}
                        {item.calcStatus}
                      </span>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="p-8 text-center text-slate-500">
                    <div className="flex flex-col items-center justify-center gap-2">
                      <Search size={32} className="text-slate-300" />
                      <p>No se encontraron equipos que coincidan con la búsqueda.</p>
                    </div>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        
        {/* Footer de la tabla */}
        <div className="p-4 border-t border-slate-200 bg-slate-50 text-sm text-slate-500 flex justify-between items-center">
          <span>Mostrando {filteredData.length} de {processedData.length} equipos</span>
        </div>
      </div>

    </div>
  );
}