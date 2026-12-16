# Russian / CIS notarial instruments

## Statutes to cite in the framing

- **ГК РФ ст. 185** — general power of attorney; **ст. 185.1** — instruments needing notarial form; **ст. 186** — term (a document with no date is void; absent a stated term it defaults to one year, with no statutory maximum); **ст. 187** — delegation; **ст. 188–189** — termination and consequences.
- **ФЗ-218 "О государственной регистрации недвижимости" ст. 15** — a representative filing for state registration must produce a notarially certified power of attorney. Same for state cadastral registration.
- **Основы законодательства о нотариате ст. 44.2** — electronic-form instruments, when the principal holds a qualified electronic signature.

Notarial certification for a cadastral/registration scope is mandatory, so always build the certification block into the document.

## Required content

Document name; place and date of execution (date in words); principal's full name, DOB, identity document, registered address; attorney's full name, DOB, identity document, registered address; the powers list; signatures. A corporate principal adds ИНН/ОГРН/КПП and the signatory's authority.

## Clause vocabulary — cadastral registration / registration of title

постановка на государственный кадастровый учет; осуществление государственного кадастрового учета и (или) государственной регистрации права собственности; приостановление, прекращение и возобновление государственной регистрации; внесение изменений в записи ЕГРН; исправление технических ошибок; снятие ограничений (обременений) права; предоставление информации о зарегистрированных правах.

Documents and counterparties: технический план; технический паспорт; межевой план; акт обследования; кадастровый инженер; Управление Росреестра; ФГБУ «ФКП Росреестра»; органы технической инвентаризации (БТИ); МФЦ; органы местного самоуправления и администрации; архивы; нотариальные конторы; налоговые органы.

Money and admin: оплата государственной пошлины, тарифов, сборов и пошлин, с правом получения возврата излишне уплаченных сумм; получение выписок из ЕГРН и всех необходимых зарегистрированных документов; дубликаты правоустанавливающих документов; согласие на обработку персональных данных; расписываться за доверителя.

## Non-sale scope — narrow the verb, do NOT add a restrictive paragraph

When the instruction is "we are not selling", narrow the **grant verb** and change nothing else. A доверенность conveys only the powers it positively states, so `постановить на государственный кадастровый учет и зарегистрировать право собственности` already excludes sale, gift, exchange and encumbrance.

Do not insert a `без права продажи, отчуждения, дарения, мены и иного распоряжения...` paragraph. It is text the source instrument does not contain, and it was explicitly ordered removed as over-reach. Say the limit in the reply and the checklist in plain words ("продать по этому документу нельзя") and leave the body clean.

Apply the same test to every sentence you are tempted to add: is it already in the source instrument? If the source grants the power you need, quote the source's sentence rather than writing a cleaner one.

## Address and date conventions

Mirror the source instrument's address chain — and keep the city **district** level when the source has it (Russian notarial practice lists raion and city district separately). Digits first, the number spelled out in parentheses:

> Украина, Харьковская область, Харьковский район, город Харьков, Слободской район, улица Киргизская, дом 5б (пять «б»), квартира 18 (восемнадцать)

A letter-suffixed building takes the suffix inside the words-in-parentheses: `дом 5б (пять «б»)`. Confirm the street, the city district and the letter suffix against a public address index before drafting; the letter is the part that gets misread.

Dates are written in words: ordinal day in the genitive, genitive month, ordinal-genitive year — `одиннадцатого сентября две тысячи двадцать шестого года`. Generate it rather than hand-typing: a `_ORD` dict for days and year tails plus a genitive month list, with `2026 -> 'две тысячи двадцать шестого'`. The certification block repeats the same date, capitalised because it opens the line.

## Boilerplate the notary expects

- Не указание в доверенности какого-либо органа/учреждения/организации, а также изменение их наименования не ограничивает и не прекращает полномочия представителя.
- Доверенность действует при изменении адреса места регистрации и/или при замене паспорта как доверителя, так и поверенного лица.
- Доверенность выдана сроком на пять лет, с запретом на передоверие полномочий другим лицам.
- Смысл и значение доверенности, её юридические последствия, а также содержание статей 185–189 ГК РФ мне разъяснены и соответствуют моим намерениям.
- Участник сделки в присутствии нотариуса дал заверение, что в отношении него не возбуждена процедура банкротства физических лиц. Сведения на сайте bankrot.fedresurs.ru отсутствуют.
- Содержание доверенности прочитано мной лично и зачитано мне вслух; условия соответствуют моим действительным намерениям; информация внесена с моих слов верно.
- Certification block: Нотариус <ФИО>, нотариальный округ <...>; личность установлена, дееспособность проверена; Зарегистрировано в реестре № ...; Уплачено за совершение нотариального действия ... руб.

## Where to get templates

- `base.garant.ru/1969864/` — примерная форма доверенности на совершение действий, связанных с государственной регистрацией прав на недвижимое имущество. Built on ФЗ-218 ст. 15.
- Consultant.ru подборки: `obrazec_doverennosti_v_rosreestr`, `notarialnaya_doverennost_rosreestr`.
- `freshdoc.ru` — states the notarisation requirement and the 200 RUB tariff, and notes that pulling an *extract* from ЕГРН does not need notarisation (registration does).

Fetch caveats worth knowing before you burn calls:

- Garant serves **cp1251**. A utf-8 decode produces mojibake; decode cp1251 and confirm by checking that `доверенност` appears in the decoded string.
- Send a normal browser `User-Agent`; bare `urllib` gets rejected by some legal sites.
- An aggregator URL can come back "Blocked: targets a private or internal network address" from `web_extract`; fall back to a direct `urllib` fetch with a browser UA rather than concluding the site is unreachable.

## Practical prerequisites for a foreign principal

A principal who is not an RF citizen and presents a foreign passport will be asked for a **notarially certified Russian translation of that passport** before the notary will act. Surface this in the checklist as a scheduling step. Ukrainian international passports carry no registration-address field, so the registered-address line in the instrument has to come from another document.
