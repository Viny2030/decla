// Idioma de la interfaz (ES/EN). El HTML se escribe en español y acá se traduce lo que
// se muestra: textos fijos (T) y textos armados con datos (R). Nombres de organismos,
// programas, proveedores y demás datos no están en el diccionario y quedan como vienen.
// Un texto nuevo en español queda sin traducir hasta agregarlo al diccionario.
(() => {
  const CFG = {"excluir": "#manual-es,#manual-en", "manual": "setManualLang", "donde": "header", "enlaces": ["/red"]};
  const T = {
   "La fuente no publicó datos nuevos": "The source has not published new data",
   "Reporte diario de licitaciones y contratos": "Daily report of tenders and contracts",
   "Reporte diario de contrataciones": "Daily procurement report",
   "Adjudicaciones COMPR.AR 2016-2026": "COMPR.AR awards 2016-2026",
   "Boletín Oficial · COMPR.AR · TGN": "Official Gazette · COMPR.AR · TGN",
   "días hábiles": "business days",
   "cruce manual (la fuente publica por períodos)": "manual cross-check (the source publishes by period)",
   "Contratos de JGM, SGP y Presidencia": "Contracts of the Chief of Cabinet Office, General Secretariat and Presidency",
   "Nómina de autoridades": "List of officials",
   "Mapa del Estado (carga manual)": "State organisation map (manual load)",
   "manual, mensual": "manual, monthly",
   "Coincidencias entre nómina y proveedores": "Matches between officials and suppliers",
   "Cálculo propio (contratos y nómina)": "Own calculation (contracts and officials)",
   "Presupuesto de la JGM 2026": "Chief of Cabinet Office budget 2026",
   "Informes de auditoría interna de la SIGEN": "SIGEN internal audit reports",
   "SIGEN (Archivo Web)": "SIGEN (web archive)",
   "semanal (puede requerir carga manual)": "weekly (may require manual load)",
   "Índice de riesgo (IRI) por organismo": "Risk index (IRI) by agency",
   "Justicia · Legislativo · Senadores · COMPR.AR": "Judiciary · Chamber of Deputies · Senate · COMPR.AR",
   "Riesgo de contratación y grafo de proveedores": "Procurement risk and supplier graph",
   "OCDE (2026) · resoluciones de cada autoridad": "OECD (2026) · resolutions from each authority",
   "Presencia en Argentina (filiales y CUIT)": "Presence in Argentina (subsidiaries and CUIT)",
   "Relevamiento propio sobre fuentes públicas": "Own survey of public sources",
   "sin fecha de corte": "no cut-off date",
   "No tiene un plazo de actualización definido.": "It has no defined update deadline.",
   "Novedades del DOJ y la SFO": "DOJ and SFO news",
   "Presupuesto y cifras verificadas": "Budget and verified figures",
   "Inflación usada para deflactar": "Inflation used for deflating",
   "INDEC vía BCRA": "INDEC via BCRA",
   "Índices macroeconómicos": "Macroeconomic indices",
   "Decisiones Administrativas": "Administrative Decisions",
   "Boletín Oficial": "Official Gazette",
   "Solo se publican cuando hay una nueva: no tienen plazo.": "They are only published when there is a new one: no deadline.",
   "Indicadores sociales": "Social indicators",
   "DEIS (Salud) · SNIC (Seguridad)": "DEIS (Health) · SNIC (Security)",
   "Anuario 2024 (DEIS) / Informe 2024 (SNIC)": "2024 Yearbook (DEIS) / 2024 Report (SNIC)",
   "quincenal": "fortnightly",
   "Declaraciones juradas": "Asset declarations",
   "Oficina Anticorrupción (datos.jus.gob.ar)": "Anti-Corruption Office (datos.jus.gob.ar)",
   "la fuente publica por ejercicio": "the source publishes by fiscal year",
   "Constancias de inscripción": "Tax registration records",
   "Magistrados, vacantes y renuncias": "Judges, vacancies and resignations",
   "Otros datasets de Justicia": "Other justice datasets",
   "Corte Suprema: composición, anuarios y presupuesto": "Supreme Court: composition, yearbooks and budget",
   "CSJN (carga manual)": "CSJN (manual load)",
   "manual, con aviso semanal de cambios": "manual, with a weekly change alert",
   "Proyectos presentados (PDA)": "Bills introduced (PDA)",
   "Presupuesto Abierto": "Open Budget",
   "Presupuesto Abierto (MECON)": "Open Budget (MECON)",
   "Autonomía presupuestaria (IAP)": "Budget autonomy (IAP)",
   "HCDN Transparencia · Directorio Legislativo · Reglamento HCDN": "HCDN Transparency · Directorio Legislativo · HCDN Rules of Procedure",
   "anual (carga manual)": "annual (manual load)",
   "Comisiones": "Committees",
   "semanal": "weekly",
   "mensual": "monthly",
   "Cargando…": "Loading…",
   "Cargando...": "Loading...",
   "Cargando datos...": "Loading data...",
   "Cargando datos…": "Loading data…",
   "Sin datos": "No data",
   "Sin datos.": "No data.",
   "Detalle": "Detail",
   "Estado": "Status",
   "Organismo": "Agency",
   "Organismos": "Agencies",
   "Proveedor": "Supplier",
   "Proveedores": "Suppliers",
   "Fuente": "Source",
   "Monto": "Amount",
   "Todos": "All",
   "Tipo": "Type",
   "Riesgo": "Risk",
   "Nombre": "Name",
   "Apellido": "Last name",
   "Archivo": "File",
   "Cómo funciona este sitio": "How this site works",
   "Relación con los otros sitios del ecosistema": "How this site connects to the rest of the ecosystem",
   "Argentina · Pesos (ARS)": "Argentina · Pesos (ARS)",
   "Caja de Ahorro": "Savings account",
   "Titular": "Holder",
   "Argentina · Dólares (USD)": "Argentina · US dollars (USD)",
   "Caja de Ahorro Dólares": "US dollar savings account",
   "Caja Ahorro Dólares": "US dollar savings account",
   "Caja de Ahorro en Dólares": "US dollar savings account",
   "Caja de Ahorro · Pesos": "Savings account · Pesos",
   "Caja de Ahorro · Dólares": "Savings account · US dollars",
   "Desde el Exterior (USD Wire)": "From abroad (USD wire)",
   "Banco": "Bank",
   "Beneficiario": "Beneficiary",
   "Dirección": "Address",
   "Cuenta USD": "USD account",
   "Número de cuenta": "Account number",
   "Número": "Number",
   "Investigador en economía política y fenómenos de corrupción. Doctor en Ciencias Económicas. Autor de la teoría de": "Researcher in political economy and corruption phenomena. PhD in Economics. Author of the theory of",
   "Investigador en economía política y fenómenos de corrupción. Autor de la teoría de": "Researcher in political economy and corruption phenomena. Author of the theory of",
   "Transferencia Regresiva de Ingresos": "Regressive Income Transfer",
   "y desarrollador del algoritmo aplicado al análisis de contrataciones públicas.": "and developer of the algorithm applied to the analysis of public procurement.",
   "Publicaciones en": "Published in",
   "(Emerald Publishing). Asesor en transparencia y auditoría algorítmica del gasto público.": "(Emerald Publishing). Adviser on transparency and algorithmic auditing of public spending.",
   "(Emerald Publishing) · Asesor en transparencia y auditoría algorítmica del gasto público.": "(Emerald Publishing) · Adviser on transparency and algorithmic auditing of public spending.",
   "📅 De dónde salen estos datos y cuándo se actualizaron": "📅 Where this data comes from and when it was updated",
   "todo al día": "all up to date",
   "Al día": "Up to date",
   "Atrasado": "Behind",
   "Dato": "Data",
   "Período que cubre": "Period covered",
   "Última carga": "Last load",
   "diaria": "daily",
   "manual": "manual",
   "Que el sitio se haya actualizado hoy no significa que el dato sea de hoy: la columna “Período que cubre” dice a qué fecha corresponde.": "A site updated today does not mean the data is from today: the “Period covered” column shows the date it refers to.",
   "📊 Dashboard": "📊 Dashboard",
   "📖 Manual": "📖 Manual",
   "📘 Manual": "📘 Manual",
   "Monitor DDJJ · Declaraciones Juradas Patrimoniales": "Asset Disclosure Monitor · Sworn Statements",
   "Ph.D. Vicente Humberto Monteverde — Algoritmos contra la Corrupción": "Ph.D. Vicente Humberto Monteverde — Algorithms against Corruption",
   "Datos OA / datos.gob.ar": "Anti-Corruption Office data / datos.gob.ar",
   "Ley 25.188 · Ley 26.857": "Law 25.188 · Law 26.857",
   "🏛️ Ejecutivo": "🏛️ Executive",
   "📋 Legislativo": "📋 Legislature",
   "⚖️ Judicial": "⚖️ Judiciary",
   "🔬 Indicadores": "🔬 Indicators",
   "🔀 Red de pasos": "🔀 Revolving-door network",
   "👤 Autor": "👤 Author",
   "Total declarantes": "Total filers",
   "Nivel Crítico": "Critical level",
   "0.1% del total": "0.1% of the total",
   "Nivel Alto": "High level",
   "0.9% del total": "0.9% of the total",
   "Score medio": "Average score",
   "0 = bajo riesgo · 100 = crítico": "0 = low risk · 100 = critical",
   "Patrimonio medio": "Average net worth",
   "Alertas activas": "Active alerts",
   "📊 Clasificación de Riesgo": "📊 Risk classification",
   "📈 Patrimonio mediano declarado (USD)": "📈 Median declared net worth (USD)",
   "🔗 Score medio por organismo (top 6, con 10 o más declarantes)": "🔗 Average score by agency (top 6, with 10 or more filers)",
   "👤 Ranking de Funcionarios — Ejecutivo": "👤 Official ranking — Executive",
   "Todos los niveles": "All levels",
   "CRÍTICO": "CRITICAL",
   "ALTO": "HIGH",
   "MEDIO": "MEDIUM",
   "BAJO": "LOW",
   "Todos los años": "All years",
   "Funcionario": "Official",
   "Cargo": "Position",
   "Bienes finales (ARS)": "Closing assets (ARS)",
   "Equiv. (USD)": "Equiv. (USD)",
   "Variación": "Change",
   "Score": "Score",
   "Nivel": "Level",
   "📊 Score por Cámara": "📊 Score by chamber",
   "📈 Distribución Patrimonial (USD)": "📈 Net worth distribution (USD)",
   "🏛️ Ranking de Legisladores": "🏛️ Legislator ranking",
   "Diputados + Senadores": "Deputies + Senators",
   "Diputados": "Deputies",
   "Senadores": "Senators",
   "Legislador/a": "Legislator",
   "Cámara": "Chamber",
   "Magistrados/as registrados": "Registered judges",
   "⚠️ Las declaraciones juradas patrimoniales del Poder Judicial": "⚠️ Asset disclosures of the Judiciary",
   "no son de acceso público": "are not publicly accessible",
   "vía OA/datos.gob.ar. Score, patrimonio y nivel de riesgo no están disponibles para este poder.": "through the Anti-Corruption Office / datos.gob.ar. Score, net worth and risk level are not available for this branch.",
   "Solicitar DDJJ al Poder Judicial (formulario oficial) →": "Request the Judiciary's disclosures (official form) →",
   "📊 Distribución por Cámara": "📊 Distribution by chamber",
   "⚖️ Justicia Federal vs. Nacional": "⚖️ Federal vs. National courts",
   "⚖️ Ranking del Poder Judicial": "⚖️ Judiciary ranking",
   "Todos los fueros": "All court branches",
   "Magistrado/a": "Judge",
   "Fuero": "Court branch",
   "🔬 Indicadores Internacionales — FATF · World Bank · TI · OCDE": "🔬 International indicators — FATF · World Bank · TI · OECD",
   "Cada DDJJ es evaluada contra 12 indicadores de cuatro marcos internacionales de integridad pública. El score se renormaliza al 100% según los indicadores con datos disponibles en los CSV públicos de la OA.": "Each disclosure is assessed against 12 indicators from four international public-integrity frameworks. The score is rescaled to 100% according to the indicators with data available in the Anti-Corruption Office public CSV files.",
   "Argentina: CPI-TI 2025 = 36/100 · WB CCI percentil 43.8 · no integra la lista gris del GAFI (salió en 2014).": "Argentina: TI-CPI 2025 = 36/100 · WB CCI percentile 43.8 · not on the FATF grey list (removed in 2014).",
   "FATF / GAFI": "FATF",
   "Grupo A — Recomendaciones R.12 · R.24 · R.25": "Group A — Recommendations R.12 · R.24 · R.25",
   "A1 · PEP Screening": "A1 · PEP Screening",
   "(peso 8%)": "(weight 8%)",
   "Identifica Personas Expuestas Políticamente por cargo (ministro, juez, senador, etc.). Score 30 si el cargo es PEP según R.12.": "Identifies Politically Exposed Persons by position (minister, judge, senator, etc.). Score 30 if the position is a PEP under R.12.",
   "(peso 7%)": "(weight 7%)",
   "Participaciones en sociedades no cotizantes o empresas propias declaradas en el detalle de bienes (R.24/25). Score 20 si tiene; 35 si además tiene bienes en un país de la lista gris/negra del GAFI.": "Holdings in unlisted companies or own businesses declared in the asset detail (R.24/25). Score 20 if any; 35 if the filer also holds assets in a country on the FATF grey or black list.",
   "Umbral ALD: efectivo >30% del patrimonio es señal de alerta. Sin datos en CSV público de OA — score 0 por ahora.": "AML threshold: cash above 30% of net worth is a warning sign. No data in the Anti-Corruption Office public CSV — score 0 for now.",
   "A4 · Jurisdicciones de riesgo": "A4 · High-risk jurisdictions",
   "País de cada bien del exterior según la DDJJ. Lista negra GAFI (Irán, Corea del Norte, Myanmar) = 40 pts; lista gris (22 países, plenario 19-jun-2026, p. ej. Bolivia, Venezuela, Kenia, Islas Vírgenes Británicas) = 20 pts.": "Country of each foreign asset according to the disclosure. FATF black list (Iran, North Korea, Myanmar) = 40 pts; grey list (22 countries, plenary of 19 Jun 2026, e.g. Bolivia, Venezuela, Kenya, British Virgin Islands) = 20 pts.",
   "Grupo B — WGI Control of Corruption 2024": "Group B — WGI Control of Corruption 2024",
   "B1 · Percentil vs. pares del mismo cargo": "B1 · Percentile vs. peers in the same position",
   "(peso 10%)": "(weight 10%)",
   "Compara el patrimonio con funcionarios argentinos del mismo cargo (no con otros países). P95 = 35 pts · P80 = 20 pts. Contexto: Argentina percentil WGI 43.8 vs promedio LAC 49.3.": "Compares net worth with Argentine officials in the same position (not with other countries). P95 = 35 pts · P80 = 20 pts. Context: Argentina WGI percentile 43.8 vs LAC average 49.3.",
   "B2 · Brecha salario >10×": "B2 · Salary gap >10×",
   "Patrimonio >10× el ingreso acumulado del mandato (4 años default). Umbral WGI 2024 para funcionarios LAC.": "Net worth >10× the income accumulated over the term (4 years by default). WGI 2024 threshold for LAC officials.",
   "Grupo C — CPI 2025 (Argentina: 36/100)": "Group C — CPI 2025 (Argentina: 36/100)",
   "C1 · Velocidad de acumulación": "C1 · Speed of accumulation",
   "IVPI vs benchmark CPI<40: bm=1.2×/año. Score 10 si >bm · 20 si >2×bm · 30 si >3×bm.": "IVPI vs CPI<40 benchmark: bm=1.2×/year. Score 10 if >bm · 20 if >2×bm · 30 if >3×bm.",
   "C2 · Sector de riesgo TI": "C2 · TI risk sector",
   "(peso 5%)": "(weight 5%)",
   "Organismo en sector de alto riesgo TI: obra pública, contratos, licitaciones, energía, minería, agro. Score 15.": "Agency in a TI high-risk sector: public works, contracts, tenders, energy, mining, agriculture. Score 15.",
   "OCDE": "OECD",
   "Grupo D — Recomendación Integridad Pública 2017": "Group D — 2017 Recommendation on Public Integrity",
   "D1 · Completitud declaratoria": "D1 · Completeness of the disclosure",
   "Pilar 5 OCDE: campos obligatorios declarados (inmuebles, vehículos, depósitos, efectivo, sociedades, deudas, ingresos).": "OECD pillar 5: mandatory fields declared (property, vehicles, deposits, cash, companies, debts, income).",
   "D2 · Conflicto de interés": "D2 · Conflict of interest",
   "(peso 13%)": "(weight 13%)",
   "Alerta amarilla (20 pts) cuando la DDJJ marca \"proveedor/contratista: SI\": puede ser proveedor del Estado o integrar comisiones de compras/recepción, hay que verificar. Alerta roja (40 pts) sólo si una sociedad suya fuera adjudicataria (hoy sin datos: la DDJJ no trae CUIT de sociedades).": "Yellow alert (20 pts) when the disclosure states \"supplier/contractor: YES\": the filer may be a State supplier or sit on purchasing or receiving committees, which must be checked. Red alert (40 pts) only if a company of theirs were awarded a contract (no data today: the disclosure does not include company tax IDs).",
   "D3 · Puerta giratoria": "D3 · Revolving door",
   "Según sus DDJJ de actividades anteriores y posteriores (MAPPAP, OA): dejó un empleo privado menos de 365 días antes de asumir, lo mantiene mientras ejerce el cargo, o pasó al sector privado menos de 365 días después de dejarlo. Score 30. Se excluyen empleadores públicos y universidades.": "According to their disclosures of previous and subsequent activities (MAPPAP, Anti-Corruption Office): left a private job less than 365 days before taking office, keeps it while in office, or moved to the private sector less than 365 days after leaving. Score 30. Public employers and universities are excluded.",
   "D4 · Evolución patrimonial": "D4 · Net worth growth",
   "Ratio acumulado vs umbral OCDE 1.5×/año de mandato. Score 10/20/35 según supere 1×/1.5×/2× el umbral.": "Accumulated ratio vs the OECD threshold of 1.5× per year in office. Score 10/20/35 depending on whether it exceeds 1×/1.5×/2× the threshold.",
   "Renormalización:": "Rescaling:",
   "A3 (efectivo), A4 (jurisdicciones), D2 (conflicto) y D3 (puertas) tienen score 0 por falta de datos en los CSV públicos de la OA. Los 12 indicadores tienen datos: el score internacional usa los pesos completos (100/100). Fuentes:": "A3 (cash), A4 (jurisdictions), D2 (conflict) and D3 (revolving door) score 0 for lack of data in the Anti-Corruption Office public CSV files. All 12 indicators have data: the international score uses the full weights (100/100). Sources:",
   "OCDE PAI": "OECD PAI",
   "Economía Política · Fenómenos Corruptivos · Algoritmos": "Political Economy · Corrupt Phenomena · Algorithms",
   "(Emerald Publishing) y Dialnet. Asesor en transparencia y auditoría algorítmica del gasto público.": "(Emerald Publishing) and Dialnet. Adviser on transparency and algorithmic auditing of public spending.",
   "💛 Apoyar este proyecto — Donaciones voluntarias": "💛 Support this project — Voluntary donations",
   "Si este proyecto te resulta útil, podés apoyarlo con una donación voluntaria.": "If you find this project useful, you can support it with a voluntary donation.",
   "🇦🇷 Argentina · Pesos (ARS)": "🇦🇷 Argentina · Pesos (ARS)",
   "TIPO": "TYPE",
   "TITULAR": "ACCOUNT HOLDER",
   "🇦🇷 Argentina · Dólares (USD)": "🇦🇷 Argentina · Dollars (USD)",
   "🌐 Desde el Exterior (USD Wire)": "🌐 From abroad (USD Wire)",
   "BANCO": "BANK",
   "BENEFICIARIO": "BENEFICIARY",
   "DIRECCIÓN": "ADDRESS",
   "CUENTA USD": "USD ACCOUNT",
   "Economía Corruptiva — Algoritmos contra la Corrupción": "Corrupt Economy — Algorithms against Corruption",
   "📂 Dataset OA": "📂 Anti-Corruption Office dataset",
   "🏛️ Oficina Anticorrupción": "🏛️ Anti-Corruption Office",
   "📊 API Resumen": "📊 API summary",
   "Herramienta experimental y académica. Resultados son indicadores algorítmicos — no implican juicio legal, acusación ni determinación de responsabilidad. Datos bajo Ley 27.275 de Acceso a la Información Pública.": "Experimental academic tool. Results are algorithmic indicators — they imply no legal judgment, accusation or determination of liability. Data under Law 27.275 on Access to Public Information.",
   "🔍 Buscar nombre, organismo…": "🔍 Search name, agency…",
   "🔍 Buscar nombre…": "🔍 Search name…",
   "🔍 Buscar nombre, cámara…": "🔍 Search name, chamber…",
   "dic-2023": "Dec 2023",
   "dic-2024": "Dec 2024",
   "Patrimonio mediano (USD)": "Median net worth (USD)",
   "Nacional": "National",
   "Federal": "Federal",
   "0.0% del total": "0.0% of the total",
   "1.9% del total": "1.9% of the total",
   "Legisladores": "Legislators",
   "Senador con aumento (Enero 2026)": "Senator with the increase (January 2026)",
   "Senador sin aumento (desacoplado)": "Senator without the increase (opted out)",
   "Dieta base (2.500 módulos)": "Base allowance (2,500 units)",
   "Gastos representación (1.000 mód.)": "Representation expenses (1,000 units)",
   "Desarraigo +100km CABA (500 mód.)": "Relocation, +100 km from Buenos Aires City (500 units)",
   "Costo por sesión (72 sen.)": "Cost per session (72 senators)",
   "Senado de la Nación": "National Senate",
   "6 años": "6 years",
   "8 años": "8 years",
   "5 años": "5 years",
   "4 años": "4 years",
   "Directo · 3 por prov.": "Direct · 3 per province",
   "Directo · 3 por estado": "Direct · 3 per state",
   "Directo · 2 por estado": "Direct · 2 per state",
   "México": "Mexico",
   "Senado de la República": "Senate of the Republic",
   "🇲🇽 México": "🇲🇽 Mexico",
   "↓ Mínimo histórico": "↓ Historic low",
   "Caja de Ahorro USD": "USD savings account",
   "Tipo de cuenta": "Account type",
   "Nómina, bloques y distritos": "Roster, caucuses and districts",
   "Nómina, bloques y provincias": "Roster, caucuses and provinces",
   "composición vigente": "current composition",
   "Asistencia por diputado (NAPE)": "Attendance by deputy (NAPE)",
   "HCDN — estadísticas de asistencia (PDF)": "HCDN — attendance statistics (PDF)",
   "diaria (la HCDN publica por período)": "daily (the Chamber publishes by period)",
   "sin actualizar hoy (se conservan los valores anteriores)": "not updated today (previous values are kept)",
   "HCDN — portal de datos (CKAN)": "HCDN — data portal (CKAN)",
   "Presupuesto HCDN (crédito y devengado)": "Chamber budget (appropriation and accrued)",
   "Presupuesto Abierto — SAF 313": "Open Budget — SAF 313",
   "diaria (la fuente publica cortes periódicos)": "daily (the source publishes periodic cut-offs)",
   "Indicadores anuales de referencia (CRC, RPS, COLS, RLS, IAD, TVD)": "Annual reference indicators (CRC, RPS, COLS, RLS, IAD, TVD)",
   "Valores fijos en el HTML: se actualizan a mano cuando se publica el balance anual.": "Fixed values in the page: updated by hand when the annual review is published.",
   "año 2025": "year 2025",
   "COLS = $226.469.155.049 / 13 leyes =": "COLS = $226,469,155,049 / 13 laws =",
   "Reportes por partido y provincia": "Reports by party and province",
   "integración vigente": "current membership",
   "Versiones taquigráficas de las sesiones": "Verbatim records of the sessions",
   "diaria (hay sesiones de marzo a noviembre)": "daily (sessions run March to November)",
   "Dieta de los senadores (recibo oficial)": "Senators' allowance (official pay slip)",
   "senado.gob.ar (recibo oficial PDF)": "senado.gob.ar (official pay slip, PDF)",
   "El monitor revisa el recibo todos los días; si el período no avanza, el Senado no publicó uno nuevo.": "The monitor checks the pay slip daily; if the period does not move, the Senate has not published a new one.",
   "recibo de Enero 2026": "January 2026 pay slip",
   "diaria (el Senado publica un recibo por mes)": "daily (the Senate publishes one pay slip a month)",
   "Presupuesto del Senado (crédito vigente)": "Senate budget (current appropriation)",
   "Presupuesto Abierto — SAF 312": "Open Budget — SAF 312",
   "manual (valor escrito en las páginas)": "manual (value written in the pages)",
   "Valor fijo en el HTML: se actualiza a mano con el último corte de Presupuesto Abierto.": "Fixed value in the page: updated by hand with the latest Open Budget cut-off.",
   "ARS por habitante · ≈ USD 4.41": "ARS per inhabitant · ≈ USD 4.41",
   "Indicadores, Metodología y Bibliografía": "Indicators, methodology and bibliography",
   "$1.020 ARS/USD (promedio TC oficial 2025). Los valores en pesos surgen del Presupuesto Interno HCDN — Tesorería Parlamentaria 2025.": "$1,020 ARS/USD (2025 average official rate). The peso values come from the Chamber's internal budget — Parliamentary Treasury 2025.",
   "$881 M ARS por banca": "$881 M ARS per seat",
   "$4.818 ARS por habitante/año": "$4,818 ARS per inhabitant/year",
   "✓ Con datos": "✓ With data",
   "Sin dato SIL": "No SIL data",
   "$ ARS / habitante / año": "$ ARS / inhabitant / year",
   "Cargo sin titular informado": "Position with no holder reported",
   "Director/a": "Director",
   "Coordinador/a": "Coordinator",
   "Jefe/a de Área": "Area Head",
   "Subgerente/a": "Assistant Manager",
   "Director/a Nacional": "National Director",
   "Coordinador/a de Departamento": "Department Coordinator",
   "Jefe/a de Unidad": "Unit Head",
   "Subdirector/a": "Deputy Director",
   "Gerente/a": "Manager",
   "Subsecretario/a": "Undersecretary",
   "Jefe/a de Departamento": "Head of Department",
   "Director/a General": "Director General",
   "Intendente/a": "Intendant",
   "Presidente/a": "President",
   "Secretario/a": "Secretary",
   "Jefe/a de División": "Division Head",
   "Coordinador/a de División": "Division Coordinator",
   "Director/a Titular": "Full Director",
   "Vocal Titular": "Full board member",
   "Vocal Suplente": "Alternate board member",
   "Vocal": "Board member",
   "Vicepresidente/a": "Vice President",
   "Director/a Suplente": "Alternate Director",
   "Supervisor/a": "Supervisor",
   "Coordinador/a General": "General Coordinator",
   "Tesorero/a": "Treasurer",
   "Director/a Ejecutivo/a": "Executive Director",
   "Auditor/a Interno/a Titular": "Internal Auditor",
   "Asesor/a Presidencial": "Presidential adviser",
   "Ver documento →": "View document →",
   "Disponible Para Adjudicar": "Ready to award",
   "Sin dato": "No data",
   "Sin dato *": "No data *",
   "- vacante": "- vacant",
   "Activo": "Active",
   "Estados Unidos": "United States",
   "Reino Unido": "United Kingdom",
   "Francia": "France",
   "Brasil": "Brazil",
   "Suiza": "Switzerland",
   "Sudáfrica": "South Africa",
   "Países Bajos": "Netherlands",
   "Alemania": "Germany",
   "Singapur": "Singapore",
   "Suecia": "Sweden",
   "Chipre": "Cyprus",
   "No disponible": "Not available",
   "Juez": "Judge",
   "Solicitar DDJJ →": "Request disclosure →",
   "Diputado Nacional": "National Deputy",
   "Senador Nacional": "National Senator",
   "carga manual": "manual load",
   "Casos y resoluciones": "Cases and resolutions",
   "ninguna sin revisar": "none left to review",
   "Cargadas 73 de las 114 resoluciones del informe.": "73 of the 114 resolutions in the report loaded."
  };
  const R = [
    [/^hasta (\d{4}-\d{2}-\d{2})$/, "through $1"],
    [/^hasta (\d{4}-\d{2})$/, "through $1"],
    [/^publicado hasta (\d{4}-\d{2}-\d{2})$/, "published through $1"],
    [/^descargada el (\d{4}-\d{2}-\d{2})$/, "downloaded on $1"],
    [/^al (\d{4}-\d{2}-\d{2})$/, "as of $1"],
    [/^generado el (\d{4}-\d{2}-\d{2})$/, "generated on $1"],
    [/^consultadas hasta (\d{4}-\d{2}-\d{2})$/, "queried through $1"],
    [/^revisado el (\d{4}-\d{2}-\d{2})$/, "reviewed on $1"],
    [/^última publicada el (\d{4}-\d{2}-\d{2})$/, "latest published on $1"],
    [/^última sesión publicada: (\d{4}-\d{2}-\d{2})$/, "latest session published: $1"],
    [/^(\d+) coincidencias$/, "$1 matches"],
    [/^(\d+) reportes guardados\.$/, "$1 reports saved."],
    [/^(\d+) vectores$/, "$1 vectors"],
    [/^ejercicios? (\d{4}(?:-\d{4})?)$/, "fiscal year $1"],
    [/^ejercicio (\d{4}), consolidado al (.+)$/, "fiscal year $1, consolidated as of $2"],
    [/^ejercicio (\d{4}) cerrado$/, "fiscal year $1, closed"],
    [/^ejercicio (\d{4}) al (\d+) Diciembre (\d{4})$/, "fiscal year $1 as of $2 December $3"],
    [/^expedientes (\d{4}-\d{4})$/, "bills $1"],
    [/^año (\d{4})$/, "year $1"],
    [/^Período (\d+) (\S+) al (\S+)$/, "Session $1, $2 to $3"],
    [/^recibo de Enero (\d{4})$/, "January $1 pay slip"],
    [/^crédito vigente (\d{4}) al (\S+)$/, "current appropriation $1 as of $2"],
    [/^dic-(\d{4}) a mar-(\d{4})$/, "Dec $1 to Mar $2"],
    [/^archivo local (.+)$/, "local file $1"],
    [/^Cargadas (\d+) de las (\d+) resoluciones del informe\.$/, "$1 of the $2 resolutions in the report are loaded."],
    [/^([\d.,]+)% del total$/, '$1% of the total'],
    [/^(.*[\d.,]+) mil M$/, '$1 bn'], [/^(\d+) de (\d+)$/, '$1 of $2'],
    [/^(USD|ARS|\$) ?([\d.,-]+) mil millones$/, '$1 $2 billion'],
    [/^(USD|ARS|\$) ?([\d.,-]+) millones$/, '$1 $2 million'],
    [/^(USD|ARS|\$) ?([\d.,-]+) mil$/, '$1 $2 thousand'],
  ];

  const originales = new WeakMap();   // nodo o elemento → texto en español
  let lang = 'es';

  function traducir(txt) {
    if (txt[0] === '[') {             // etiquetas de un gráfico, guardadas como lista
      try { return JSON.stringify(JSON.parse(txt).map(x => typeof x === 'string' ? traducir(x) : x)); } catch (e) {}
    }
    const limpio = txt.replace(/\s+/g, ' ').trim();
    if (!limpio) return txt;
    let en = Object.prototype.hasOwnProperty.call(T, limpio) ? T[limpio] : undefined;
    if (en === undefined) {
      for (const [re, por] of R) if (re.test(limpio)) { en = limpio.replace(re, por); break; }
    }
    if (en === undefined && limpio.includes(' · ')) {   // listas "A · B · C": se traduce cada parte conocida
      const partes = limpio.split(' · ').map(p => Object.prototype.hasOwnProperty.call(T, p) ? T[p] : p);
      if (partes.join(' · ') !== limpio) en = partes.join(' · ');
    }
    if (en === undefined) return txt;
    return txt.match(/^\s*/)[0] + en + txt.match(/\s*$/)[0];
  }

  // Números escritos a la argentina → formato inglés (28.975 → 28,975 · 12,5% → 12.5%).
  // Lo que ya está en formato inglés (1,234) no se toca.
  const numeros = t => t
    .replace(/(?<![\d.,])[1-9]\d{0,2}(?:\.\d{3})+(?:,\d+)?(?!\d|[.,]\d)/g, n => n.replace(/[.,]/g, c => c === '.' ? ',' : '.'))
    .replace(/(?<![\d.,])(\d+),(\d{1,2}|\d{4,})(?!\d|,\d)/g, '$1.$2');
  const aIngles = txt => {
    const en = traducir(txt);
    if (txt[0] === '[') {
      try { return JSON.stringify(JSON.parse(en).map(x => typeof x === 'string' ? numeros(x) : x)); } catch (e) {}
    }
    return numeros(en);
  };

  const fuera = el => !el || el.closest('script,style,[data-no-i18n]' + (CFG.excluir ? ',' + CFG.excluir : ''));

  function campo(obj, clave, leer, escribir) {
    const guardados = originales.get(obj) || {};
    const actual = leer();
    // Si la página reescribió el texto, ese es el nuevo original
    if (!guardados[clave] || (actual !== guardados[clave].es && actual !== guardados[clave].en))
      guardados[clave] = { es: actual, en: aIngles(actual) };
    originales.set(obj, guardados);
    const nuevo = guardados[clave][lang];
    if (nuevo !== actual) escribir(nuevo);
  }

  function nodo(n) {
    if (n.nodeType === 3) {
      if (!fuera(n.parentElement)) campo(n, 'txt', () => n.nodeValue, v => { n.nodeValue = v; });
      return;
    }
    if (n.nodeType !== 1 || fuera(n)) return;
    for (const a of ['title', 'placeholder'])
      if (n.hasAttribute(a)) campo(n, a, () => n.getAttribute(a), v => n.setAttribute(a, v));
    n.childNodes.forEach(nodo);
  }

  // Texto dibujado en canvas (ejes, globos y rótulos de los gráficos): no pasa por el DOM
  const pincel = window.CanvasRenderingContext2D && window.CanvasRenderingContext2D.prototype;
  if (pincel) {
    const pintar = pincel.fillText;
    const hechos = new Map();
    pincel.fillText = function (t, ...resto) {
      if (lang === 'en' && typeof t === 'string' && !fuera(this.canvas)) {
        if (!hechos.has(t)) hechos.set(t, aIngles(t).replace(/\bbillones\b|\bbill\.(?!\w)/g, 'trillion'));
        t = hechos.get(t);
      }
      return pintar.call(this, t, ...resto);
    };
  }

  // Los gráficos en canvas: se traducen las etiquetas antes de cada dibujo
  if (window.Chart) Chart.register({
    id: 'i18n',
    beforeUpdate(chart) {
      const d = chart.data;
      if (d.labels) campo(d, 'labels', () => JSON.stringify(d.labels), v => { d.labels = JSON.parse(v); });
      d.datasets.forEach(s => { if (s.label) campo(s, 'label', () => s.label, v => { s.label = v; }); });
    },
  });

  // Botones ES / EN: si la página no los trae, se agregan al encabezado
  function botones() {
    if (document.querySelector('.lang-btn')) return;
    const estilo = document.createElement('style');
    estilo.textContent = '.lang-switch{display:inline-flex;gap:4px;margin-left:10px;vertical-align:middle;position:relative;z-index:20}' +
      '.lang-switch.flota{position:fixed;top:10px;right:12px;z-index:9999}' +
      '.lang-btn{background:#fff;border:1px solid #64748b;color:#334155;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:600;cursor:pointer}' +
      '.lang-btn[aria-pressed=true]{background:#334155;color:#fff}';
    document.head.appendChild(estilo);
    const caja = document.createElement('div');
    caja.className = 'lang-switch';
    caja.setAttribute('data-no-i18n', '');
    caja.setAttribute('role', 'group');
    caja.setAttribute('aria-label', 'Idioma / Language');
    caja.innerHTML = '<button type="button" class="lang-btn" data-lang="es">ES</button><button type="button" class="lang-btn" data-lang="en">EN</button>';
    const donde = CFG.donde && document.querySelector(CFG.donde);
    if (!donde) caja.classList.add('flota');
    if (donde && CFG.alInicio) donde.insertBefore(caja, donde.children[1] || null);
    else (donde || document.body).appendChild(caja);
  }

  // Los enlaces a páginas que ya son bilingües llevan el idioma elegido
  function enlaces() {
    (CFG.enlaces || []).forEach(ruta => document.querySelectorAll('a[href^="' + ruta + '"]').forEach(a => {
      const u = new URL(a.getAttribute('href'), location.href);
      if (u.pathname !== ruta) return;
      if (lang === 'en') u.searchParams.set('lang', 'en'); else u.searchParams.delete('lang');
      a.setAttribute('href', u.pathname + u.search + u.hash);
    }));
  }

  const titulo = document.title;
  function poner(nuevo) {
    lang = nuevo;
    document.documentElement.lang = nuevo;
    try { localStorage.setItem('lang', nuevo); } catch (e) {}
    nodo(document.body);
    document.title = nuevo === 'en' ? traducir(titulo) : titulo;
    document.querySelectorAll('.lang-btn').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === nuevo));
    enlaces();
    if (window.Chart) Object.values(Chart.instances).forEach(c => c.update());
    if (CFG.manual && typeof window[CFG.manual] === 'function') window[CFG.manual](nuevo);
  }

  function iniciar() {
    botones();
    new MutationObserver(cambios => {
      if (lang === 'es') return;
      for (const c of cambios) {
        if (c.type === 'childList') c.addedNodes.forEach(nodo);
        else nodo(c.target);
      }
    }).observe(document.body, { subtree: true, childList: true, characterData: true,
                                attributes: true, attributeFilter: ['title', 'placeholder'] });
    document.querySelectorAll('.lang-btn').forEach(b => b.addEventListener('click', () => poner(b.dataset.lang)));
    let inicial = new URLSearchParams(location.search).get('lang');
    if (!inicial) { try { inicial = localStorage.getItem('lang'); } catch (e) {} }
    poner(inicial === 'en' ? 'en' : 'es');
    window.ponerIdioma = poner;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
