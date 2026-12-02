# DATA_DICTIONARY

accounts_user: id UUID PK, username text уникальный логин до 150 без символа @, email text обязательный уникальный до 254, first_name text, last_name text, middle_name text необязательное отчество до 150, phone text необязательный телефон до 32, password text хеш Django, is_active bool, is_staff bool, is_superuser bool, date_joined timestamptz, last_login timestamptz nullable, updated_at timestamptz. Группы и разрешения — штатные таблицы auth. organization_id, должность, бизнес-роль, лицензия, паспорт, ИНН и СНИЛС отсутствуют. Уникальные индексы LOWER(username) и LOWER(email).

contract: id UUID, organization_id UUID, number nullable text, date date, total_amount decimal, status text, current_version int. contract_party: contract_id, party_id, role, snapshot JSONB. contract_work: contract_id, work_type_id, amount decimal. payment: amount decimal, date, external_id. document: version, sha256, storage_key. Остальные поля уточнить до миграций.
