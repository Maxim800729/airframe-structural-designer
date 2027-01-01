// English source strings are stable keys. Translate text nodes without replacing
// labels, links, input elements, or their event handlers.
const ru = {
  'Quarter-chord sweep': 'Стреловидность по ¼ хорды',
  'Trailing-edge kink from root': 'Излом задней кромки от корня',
  'Sweep is measured at quarter chord; with a kink it applies to the outer panel.': 'Стреловидность измеряется по ¼ хорды; при изломе относится к внешней панели.',
  'Zero disables the kink. Positive sweep moves tips aft.': 'Ноль выключает излом. Положительный угол смещает законцовки назад.',
  'Load swept-wing example': 'Пример стреловидного крыла',
  '{angle}° · outer quarter chord': '{angle}° · ¼ хорды внешней панели',
  '{angle}° · quarter chord': '{angle}° · по линии ¼ хорды',
  'Symmetric wing, span {span} metres, quarter-chord sweep {angle} degrees, kink {kink} metres from root.': 'Симметричное крыло, размах {span} м, стреловидность по ¼ хорды {angle}°, излом на {kink} м от корня.',
  'Quarter-chord sweep must be between -45 and 45 degrees': 'Стреловидность по ¼ хорды должна быть от −45° до 45°',
  'Kink must be at least 0.05 m from root and tip, or zero to disable': 'Излом должен отстоять от корня и конца минимум на 0,05 м; ноль выключает излом',
  'Kink chord must be at least 0.01 m; adjust kink position or sweep': 'Хорда в изломе должна быть не менее 0,01 м; измените положение излома или стреловидность',
  'Rebuild and restart the Java application to enable swept geometry.': 'Пересоберите и перезапустите приложение, чтобы включить стреловидную геометрию.',
  'Airframe · Wing analysis': 'Airframe · Расчёт крыла',
  'Skip to analysis': 'Перейти к расчёту',
  'Application navigation': 'Навигация приложения',
  'Airframe home': 'Главная Airframe',
  'Wing analysis': 'Расчёт крыла',
  'Model assumptions': 'Допущения модели',
  'Structural Designer': 'Проектирование конструкции',
  'Interface language': 'Язык интерфейса',
  'Connecting to Java API': 'Подключение к серверу',
  'Java API connected': 'Сервер подключён',
  'Java API unavailable': 'Сервер недоступен',
  'ENGINEERING WORKBENCH': 'ИНЖЕНЕРНОЕ ПРИЛОЖЕНИЕ',
  'Shape the planform. Explore the structural response.': 'Задайте форму крыла. Исследуйте усилия и прогиб.',
  'Import project': 'Открыть проект',
  'Export JSON': 'Сохранить JSON',
  'MODEL SETUP': 'НАСТРОЙКА МОДЕЛИ',
  'Parameters': 'Параметры',
  'Reference case': 'Пример расчёта',
  'Wing geometry': 'Геометрия крыла',
  'Semi-span': 'Полуразмах',
  'Root chord': 'Корневая хорда',
  'Tip chord': 'Концевая хорда',
  'Symmetric trapezoid · Quarter-chord sweep 0°.': 'Симметричная трапеция · Стреловидность по ¼ хорды 0°.',
  'NACA 00xx thickness': 'Толщина профиля NACA 00xx',
  'Symmetric airfoil · Closed trailing edge · No twist': 'Симметричный профиль · Замкнутая задняя кромка · Без крутки',
  'Spars & ribs': 'Лонжероны и нервюры',
  'Include structure in NX': 'Построить силовой набор в NX',
  'Front spar': 'Передний лонжерон',
  'Rear spar': 'Задний лонжерон',
  'Maximum rib pitch': 'Максимальный шаг нервюр',
  'Spar web': 'Стенка лонжерона',
  'Rib thickness': 'Толщина нервюры',
  'Uniform rib bays include root and tips. No flanges, cutouts, skin or strength sizing.': 'Нервюры расположены с равным шагом, включая корень и законцовки. Без полок, вырезов, обшивки и подбора прочности.',
  'Load & stiffness': 'Нагрузка и жёсткость',
  'Uniform load': 'Распределённая нагрузка',
  'A negative value reverses the load direction.': 'Отрицательное значение меняет направление нагрузки.',
  'Young’s modulus': 'Модуль упругости',
  'Second moment of area': 'Момент инерции сечения',
  'Analyze wing': 'Рассчитать крыло',
  'Ready to calculate': 'Готово к расчёту',
  'Equivalent beam model': 'Эквивалентная балочная модель',
  'Fixed root · Free tip · Constant E·I': 'Заделка в корне · Свободный конец · Постоянная E·I',
  'Analysis summary': 'Результаты расчёта',
  'ROOT SHEAR DEMAND': 'ПОПЕРЕЧНАЯ СИЛА В КОРНЕ',
  'Resultant of outboard load': 'Равнодействующая внешней нагрузки',
  'ROOT BENDING MOMENT': 'ИЗГИБАЮЩИЙ МОМЕНТ В КОРНЕ',
  'Maximum along the semi-span': 'Максимум по полуразмаху',
  'TIP DEFLECTION': 'ПРОГИБ ЗАКОНЦОВКИ',
  'Signed transverse displacement': 'Поперечное перемещение с учётом знака',
  'FULL WING AREA': 'ПЛОЩАДЬ ВСЕГО КРЫЛА',
  'Planform geometry': 'Геометрия в плане',
  'GEOMETRY OVERVIEW': 'ОБЗОР ГЕОМЕТРИИ',
  'Wing planform': 'Крыло в плане',
  'Top view · metres': 'Вид сверху · метры',
  'Wing planform will appear after analysis': 'План крыла появится после расчёта',
  'Calculate a model to view the wing planform.': 'Выполните расчёт, чтобы увидеть план крыла.',
  'Structure geometry will appear after analysis.': 'Силовой набор появится после расчёта.',
  'Full span': 'Полный размах',
  'Taper ratio': 'Отношение концевой хорды к корневой',
  'Idealization': 'Идеализация',
  '0° at quarter chord': '0° по линии ¼ хорды',
  'Chords describe the planform.': 'Хорды задают форму в плане.',
  'Beam stiffness is entered separately.': 'Жёсткость балки задаётся отдельно.',
  'SECTION GEOMETRY': 'ГЕОМЕТРИЯ СЕЧЕНИЯ',
  'Airfoil profile': 'Профиль крыла',
  'Symmetric airfoil section': 'Симметричный профиль крыла',
  'Normalized profile · Equal scale on both axes · CAD geometry does not derive beam stiffness.': 'Нормированный профиль · Одинаковый масштаб по осям · Геометрия CAD не определяет жёсткость балки.',
  'STRUCTURAL RESPONSE': 'УСИЛИЯ И ДЕФОРМАЦИИ',
  'Along the semi-span': 'Распределение по полуразмаху',
  'Download CSV': 'Скачать CSV',
  'Shear force': 'Поперечная сила',
  'Bending moment': 'Изгибающий момент',
  'Deflection': 'Прогиб',
  'Shear force distribution': 'Распределение поперечной силы',
  'Bending moment distribution': 'Распределение изгибающего момента',
  'Transverse deflection distribution': 'Распределение прогиба',
  'Inspect a spanwise station': 'Выбрать сечение по размаху',
  'Shear': 'Сила',
  'Moment': 'Момент',
  'Know the model': 'О модели',
  'Assumptions, units & CAD integration': 'Допущения, единицы и связь с CAD',
  'This is a linear-elastic, small-deflection Euler–Bernoulli beam under a static uniform load. The root is fixed and the tip is free. E and I are constant; torsion, buckling, fatigue and aeroelastic coupling are outside this model.': 'Линейно-упругая балка Эйлера — Бернулли с малыми прогибами под статической равномерной нагрузкой. Корень закреплён, конец свободен. E и I постоянны. Кручение, потеря устойчивости, усталость и аэроупругость не учитываются.',
  'Geometry and stiffness are independent.': 'Геометрия и жёсткость независимы.',
  'Chord dimensions control the planform and its area. They do not automatically change I or the applied load.': 'Хорды определяют форму крыла в плане и его площадь. Они не изменяют автоматически I и приложенную нагрузку.',
  'Build in NX.': 'Построение в NX.',
  'Export JSON, then': 'Сохраните JSON, затем',
  'download the NX journal': 'скачайте журнал NX',
  '. Save both files in the same folder and play the journal inside NX. With structure enabled it creates separate solid spar webs and ribs, trimmed to the wing profile. The reference wing envelope is hidden; it is not a skin. Joints overlap. A new millimetre part and dimension report are saved in the generated subfolder. NX runs locally, separately from Docker. This educational geometry does not assess airworthiness.': '. Сохраните оба файла в одной папке и запустите журнал в NX. При включённом силовом наборе будут построены отдельные тела стенок лонжеронов и нервюр по профилю крыла. Опорное тело крыла скрыто; это не обшивка. В стыках тела перекрываются. Новая деталь в миллиметрах и отчёт о размерах сохраняются в подпапке generated. NX работает локально, отдельно от Docker. Учебная геометрия не служит оценкой лётной годности.',
  'AIRFRAME / Engineering through code': 'AIRFRAME / Инженерные задачи через код',
  'Java 21 · Spring Boot · SI units': 'Java 21 · Spring Boot · Единицы СИ',
  'm': 'м', 'mm': 'мм', 'm²': 'м²', 'm⁴': 'м⁴', 'kN': 'кН', 'kN·m': 'кН·м', 'N/m': 'Н/м', 'GPa': 'ГПа',
  'x / m': 'x / м', 'x = — m': 'x = — м',
  'Parameters changed · recalculate to update': 'Параметры изменены · повторите расчёт',
  'Calculating…': 'Расчёт…',
  'Calculating with the Java API…': 'Выполняется расчёт на сервере…',
  '{count} stations · analysis complete': 'Сечений: {count} · расчёт завершён',
  'Analysis failed · previous results are not current': 'Ошибка расчёта · прежние результаты неактуальны',
  'Analysis not updated': 'Результаты не обновлены',
  'Aspect ratio {value}': 'Удлинение {value}',
  'NX structure: 4 spar webs · {count} ribs · actual pitch {pitch} m. Geometry only; I remains prescribed.': 'Силовой набор NX: 4 стенки лонжеронов · нервюр: {count} · шаг {pitch} м. Только геометрия; I задаётся отдельно.',
  'NX structure disabled · Wing envelope only': 'Силовой набор NX выключен · Только внешняя форма крыла',
  '{value} metres from the root': '{value} м от корня',
  'Symmetric trapezoidal wing, full span {span} metres, selected station {station} metres from root. Quarter-chord sweep zero degrees. Planform display only.': 'Симметричное трапециевидное крыло, размах {span} м, выбранное сечение на расстоянии {station} м от корня. Стреловидность по ¼ хорды 0°. Показана геометрия в плане.',
  'Quarter-chord sweep: 0 degrees': 'Стреловидность по ¼ хорды: 0°',
  'ROOT / FIXED SUPPORT': 'КОРЕНЬ / ЗАДЕЛКА',
  '{value} m full span': 'Размах {value} м',
  'Enter a finite number in every field.': 'Введите конечное число в каждом поле.',
  'The project contains missing or invalid parameters.': 'В проекте отсутствуют параметры или указаны неверные значения.',
  'The server could not analyze these values.': 'Сервер не смог выполнить расчёт с этими значениями.',
  'The API did not respond in time. Check that the Java server is running.': 'Сервер не ответил вовремя. Проверьте, запущено ли приложение.',
  'Failed to fetch': 'Не удалось подключиться к серверу.',
  'Rebuild and restart the Java application to enable airfoil geometry.': 'Пересоберите и перезапустите приложение, чтобы включить геометрию профиля.',
  'Choose a project JSON file smaller than 128 KB.': 'Выберите файл проекта JSON размером менее 128 КБ.',
  'This is not a supported Airframe project file (schema 1, SI units).': 'Файл не является поддерживаемым проектом Airframe (схема 1, единицы СИ).',
  'Check the highlighted input values.': 'Проверьте выделенные значения.',
  'Invalid JSON. Supply finite numeric values for all required fields.': 'Некорректный JSON. Укажите конечные числовые значения во всех обязательных полях.',
  'Span and chords must be finite and positive': 'Размах и хорды должны быть конечными положительными числами',
  'Geometry exceeds the supported numeric range': 'Размеры геометрии выходят за допустимый числовой диапазон',
  'Input magnitudes exceed the supported numeric range': 'Входные величины выходят за допустимый числовой диапазон',
  'Airfoil thickness ratio must be between 0.06 and 0.24': 'Относительная толщина профиля должна быть от 0,06 до 0,24',
  'Uniform load (N/m) must be finite': 'Распределённая нагрузка (Н/м) должна быть конечным числом',
  'Flexural rigidity E*I must be finite and positive': 'Изгибная жёсткость E·I должна быть конечной и положительной',
  'Structure parameters must be finite': 'Параметры силового набора должны быть конечными числами',
  'Spars must lie between 5% and 95% chord, at least 5% chord apart': 'Лонжероны должны находиться между 5% и 95% хорды, с расстоянием не менее 5% хорды',
  'Rib pitch must be 0.05..5 m and wall thicknesses 0.001..0.05 m': 'Шаг нервюр должен быть от 0,05 до 5 м, толщины — от 1 до 50 мм',
  'Choose a larger rib pitch: at most 201 ribs are supported': 'Увеличьте шаг: допускается не более 201 нервюры',
  'Spar wall exceeds 2% of the smallest chord': 'Толщина стенки лонжерона превышает 2% наименьшей хорды',
  'Rib thickness exceeds 10% of the actual rib pitch': 'Толщина нервюры превышает 10% фактического шага',
  'Unsupported rib count': 'Недопустимое количество нервюр',
  'The file is not valid JSON.': 'Файл содержит некорректный JSON.',
  'Enter a number.': 'Введите число.',
  'Fill in this field.': 'Заполните это поле.',
  'Enter a value of at least {min}.': 'Введите значение не меньше {min}.',
  'Enter a value no greater than {max}.': 'Введите значение не больше {max}.'
};

let language = navigator.language?.startsWith('ru') ? 'ru' : 'en';
try { const saved = localStorage.getItem('airframe.language'); if (saved === 'ru' || saved === 'en') language = saved; } catch { /* Storage is optional. */ }
export const locale = () => language === 'ru' ? 'ru-RU' : 'en-US';
export const t = (key, values = {}) => (language === 'ru' ? ru[key] ?? key : key).replace(/\{(\w+)\}/g, (match, name) => values[name] ?? match);
const dynamic = new Map();
export function setText(id, key, values = {}) {
  dynamic.set(id, { key, values });
  document.getElementById(id).textContent = t(key, values);
}

export function localizeValidation(form) {
  for (const input of form.querySelectorAll('input[type="number"]')) {
    input.setCustomValidity('');
    if (input.validity.badInput) input.setCustomValidity(t('Enter a number.'));
    else if (input.validity.valueMissing) input.setCustomValidity(t('Fill in this field.'));
    else if (input.validity.rangeUnderflow) input.setCustomValidity(t('Enter a value of at least {min}.', {min: input.min}));
    else if (input.validity.rangeOverflow) input.setCustomValidity(t('Enter a value no greater than {max}.', {max: input.max}));
  }
}

export function initLanguage(onChange) {
  const textNodes = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (node.parentElement?.closest('script, style')) continue;
    const key = node.nodeValue.trim();
    if (Object.hasOwn(ru, key)) textNodes.push({ node, key, source: node.nodeValue });
  }
  const attributes = [...document.querySelectorAll('[aria-label]')].map(node => ({ node, key: node.getAttribute('aria-label') }));
  function apply() {
    document.documentElement.lang = language;
    document.title = t('Airframe · Wing analysis');
    for (const { node, key, source } of textNodes) if (node.isConnected) node.nodeValue = source.replace(key, t(key));
    for (const { node, key } of attributes) node.setAttribute('aria-label', t(key));
    for (const [id, { key, values }] of dynamic) document.getElementById(id).textContent = t(key, values);
    for (const code of ['ru', 'en']) document.getElementById(`language-${code}`).setAttribute('aria-pressed', String(code === language));
    onChange();
  }
  for (const code of ['ru', 'en']) document.getElementById(`language-${code}`).addEventListener('click', () => {
    language = code;
    try { localStorage.setItem('airframe.language', code); } catch { /* Storage is optional. */ }
    apply();
  });
  apply();
}
