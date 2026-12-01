# Концептуальная ER-диаграмма (не финальная схема)
```mermaid
erDiagram
 ORGANIZATION ||--o{ CONTRACT : owns
 CONTRACT ||--o{ CONTRACT_PARTY : includes
 PARTY ||--o{ CONTRACT_PARTY : participates
 CONTRACT ||--o{ CONTRACT_PROPERTY : includes
 PROPERTY ||--o{ CONTRACT_PROPERTY : linked
 CONTRACT ||--o{ CONTRACT_WORK : orders
 WORK_TYPE ||--o{ CONTRACT_WORK : classifies
 CONTRACT ||--o{ ESTIMATE_ITEM : prices
 CONTRACT ||--o{ PAYMENT_OBLIGATION : schedules
 CONTRACT ||--o{ PAYMENT : receives
 CONTRACT ||--o{ STAGE : plans
 CONTRACT ||--o{ CONTRACT_VERSION : snapshots
 CONTRACT_VERSION ||--o{ DOCUMENT : generates
 CONTRACT ||--o{ REGISTRATION : registers
```
