import json,re
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1]
h=(R/'app/index.html').read_text(); p=h.index('const CORE_WORDS = ')+len('const CORE_WORDS = '); core=json.JSONDecoder().raw_decode(h[p:])[0]
f=R/'app/dictionary-extra.js'; raw=f.read_text(); extra=json.loads(raw[raw.index('=')+1:].strip().rstrip(';'))
rows=[
('wedding','свадьба','сущ.','A1','They are planning their wedding for June.','Они планируют свадьбу на июнь.'),
('application','заявление; заявка; приложение','сущ.','A2','I sent my application to the university.','Я отправил заявление в университет.'),
('department','отдел; кафедра; департамент','сущ.','A2','She works in the marketing department.','Она работает в отделе маркетинга.'),
('friendship','дружба','сущ.','A2','Their friendship began at school.','Их дружба началась в школе.'),
('height','высота; рост','сущ.','A2','The height of the building is impressive.','Высота здания впечатляет.'),
('history','история','сущ.','A2','I have always been interested in history.','Я всегда интересовался историей.'),
('mistake','ошибка','сущ.','A2','Everyone makes a mistake sometimes.','Каждый иногда совершает ошибки.'),
('cooperate','сотрудничать; взаимодействовать','гл.','B1','The two teams must cooperate to finish the project.','Две команды должны сотрудничать, чтобы завершить проект.'),
('observe','наблюдать; замечать','гл.','B1','Scientists observe how the animals behave.','Учёные наблюдают за поведением животных.'),
('refer','ссылаться; направлять; относиться','гл.','B1','Please refer to the instructions before starting.','Перед началом ознакомься с инструкциями.'),
('reflect','размышлять; отражать','гл.','B1','Take a moment to reflect on your progress.','Найди минуту, чтобы обдумать свой прогресс.'),
('select','выбирать; отбирать','гл.','B1','You can select a language in the settings.','В настройках можно выбрать язык.'),
('enormous','огромный; громадный','прил.','B2','The city has undergone enormous changes.','Город претерпел огромные изменения.'),
('external','внешний; наружный','прил.','B2','The device needs an external power source.','Устройству нужен внешний источник питания.'),
('frequent','частый; частотный','прил.','B2','Frequent breaks can help you stay focused.','Частые перерывы помогают сохранять концентрацию.'),
('instance','пример; случай','сущ.','B2','This is one instance of a wider problem.','Это один из примеров более широкой проблемы.'),
('internal','внутренний; внутриведомственный','прил.','B2','The company conducted an internal review.','Компания провела внутреннюю проверку.'),
('layer','слой; уровень','сущ.','B2','A thin layer of snow covered the road.','Тонкий слой снега покрыл дорогу.'),
('logical','логичный; логический','прил.','B2','Your conclusion seems logical.','Твой вывод кажется логичным.'),
('minor','незначительный; второстепенный; несовершеннолетний','прил.','B2','The report contains a few minor errors.','В отчёте есть несколько незначительных ошибок.'),
('range','диапазон; ряд; ассортимент','сущ.','B2','The course covers a wide range of topics.','Курс охватывает широкий круг тем.'),
('elevate','повышать; поднимать','гл.','C1','The new policy could elevate living standards.','Новая политика может повысить уровень жизни.'),
('encompass','охватывать; включать в себя','гл.','C1','The role encompasses several different responsibilities.','Эта должность включает несколько разных обязанностей.'),
('hierarchy','иерархия; система подчинения','сущ.','C1','The organisation has a clear management hierarchy.','В организации существует чёткая управленческая иерархия.'),
('marginal','незначительный; предельный; маргинальный','прил.','C1','The changes had only a marginal effect.','Изменения оказали лишь незначительное влияние.'),
('mediate','посредничать; выступать посредником','гл.','C1','A neutral expert was asked to mediate the dispute.','Нейтрального эксперта попросили выступить посредником в споре.'),
('obscure','неясный; малоизвестный; затемнять','прил.','C1','The article refers to an obscure historical event.','В статье упоминается малоизвестное историческое событие.'),
('prominent','видный; выдающийся; заметный','прил.','C1','She became a prominent figure in the field.','Она стала заметной фигурой в этой области.'),
('render','делать; приводить в определённое состояние; предоставлять','гл.','C1','The new evidence may render the old theory unreliable.','Новые доказательства могут сделать старую теорию ненадёжной.'),
('restore','восстанавливать; возвращать','гл.','C1','The project aims to restore the historic building.','Проект направлен на восстановление исторического здания.'),
('scope','объём; рамки; сфера','сущ.','C1','The report is beyond the scope of this discussion.','Этот отчёт выходит за рамки данного обсуждения.'),
]
norm=lambda s:re.sub(r'\s+',' ',s.strip().casefold().replace('’',"'"))
seen={norm(x['word']) for x in core+extra}; added=[]
for w,tr,pos,lev,en,ru in rows:
 if norm(w) in seen: continue
 if norm(w) not in norm(en): raise ValueError('example mismatch '+w)
 added.append({'level':lev,'word':w,'translation':tr,'example':en,'exampleRu':ru,'pos':pos,'source':'WordUp editorial — Batch29 curated entry'}); seen.add(norm(w))
extra.extend(added)
f.write_text('window.WORDUP_EXTRA_WORDS = '+json.dumps(extra,ensure_ascii=False,separators=(',',':'))+';\n')
print('Added',len(added),'cards',dict(Counter(x['level'] for x in added)))
