# DATA_DICTIONARY

contract: id UUID, organization_id UUID, number nullable text, date date, total_amount decimal, status text, current_version int. contract_party: contract_id, party_id, role, snapshot JSONB. contract_work: contract_id, work_type_id, amount decimal. payment: amount decimal, date, external_id. document: version, sha256, storage_key. Остальные поля уточнить до миграций.
