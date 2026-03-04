"""Identity-domain event type constants.

All event types emitted by the identity-service. These must
match the constants in tp360_shared.events.types but are kept
here for easy reference within the identity domain.
"""

CANDIDATE_CREATED = "candidate.created"
CANDIDATE_UPDATED = "candidate.updated"
CANDIDATE_PROFILE_UPDATED = "candidate.profile_updated"
CANDIDATE_MERGED = "candidate.merged"
CANDIDATE_LINKED_TO_ORG = "candidate.linked_to_org"
RESUME_STORED = "resume.stored"
RESUME_VERSION_CREATED = "resume.version_created"
RESUME_STATUS_CHANGED = "resume.status_changed"
WORK_PREFERENCES_UPDATED = "work_preferences.updated"
SEARCH_INDEX_UPDATED = "search_index.updated"
