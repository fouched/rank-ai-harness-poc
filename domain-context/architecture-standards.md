# Multi-Stack Architecture Standards (Spring Boot + React)

- **Java (Spring Boot 3.x / Java 21):**
  - Package layout: `com.rank.wallet.{api,domain,application,infrastructure}`.
  - REST Controllers (`api`) must only call Application Services (`application`), never Spring Data Repositories (`infrastructure`) directly.
  - All mutating service methods must be annotated with `@Transactional`.

- **React (TypeScript):**
  - All API calls must use typed DTOs aligned with `openapi-wallet-spec.yaml`.
  - Forms handling deposits or limits must enforce client-side validation AND display backend regulatory rejection reasons clearly without swallowing HTTP 403/422 errors.
