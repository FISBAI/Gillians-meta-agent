# GoHighLevel API Reference

## Authentication
GHL uses OAuth 2.0 and API key-based authentication. All requests require a valid API key or access token in the Authorization header.

```
Authorization: Bearer {access_token}
```

## Base URL
```
https://services.leadconnectorhq.com
```

---

## Key Endpoints

### Contacts
| Method | Endpoint | Description |
|---|---|---|
| GET | `/contacts/{contactId}` | Get a single contact by ID |
| GET | `/contacts/search` | Search contacts by query |
| POST | `/contacts/` | Create a new contact |
| PUT | `/contacts/{contactId}` | Update a contact |
| DELETE | `/contacts/{contactId}` | Delete a contact |

### Opportunities (Pipeline)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/opportunities/{id}` | Get a single opportunity |
| GET | `/opportunities/search` | Search opportunities |
| POST | `/opportunities/` | Create a new opportunity |
| PUT | `/opportunities/{id}` | Update an opportunity |
| PATCH | `/opportunities/{id}/status` | Update opportunity status |

### Forms
| Method | Endpoint | Description |
|---|---|---|
| GET | `/forms/` | Get all forms for a location |
| GET | `/forms/submissions` | Get form submissions |

### Funnels
| Method | Endpoint | Description |
|---|---|---|
| GET | `/funnels/funnel/list` | Get all funnels |
| GET | `/funnels/page` | Get funnel pages |

### Workflows
| Method | Endpoint | Description |
|---|---|---|
| GET | `/workflows/` | Get all workflows for a location |

---

## Common Parameters
- `locationId`: The GHL sub-account (location) ID. Required for most endpoints.
- `contactId`: The unique ID of a contact.
- `pipelineId`: The unique ID of a pipeline.
- `stageId`: The unique ID of a pipeline stage.

---

## Tracking Integration
To verify Meta Pixel and CAPI integration in GHL:
1. Navigate to Settings → Integrations → Facebook.
2. Confirm the Pixel ID matches the one in Meta Events Manager.
3. Verify CAPI is enabled and the access token is valid.
4. Use Meta's Test Events tool to confirm events are firing correctly.

---

## Notes
- GHL's API documentation is available at: https://highlevel.stoplight.io/docs/integrations/
- Rate limits apply; avoid excessive API calls in short periods.
- Always test API calls in a staging environment before applying to production.
