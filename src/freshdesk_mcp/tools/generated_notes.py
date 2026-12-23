"""What each generated write, delete and restricted-read tool changes or returns, and whether it can be undone.

Appended to the tool description by generated.py. Written against the vendor's public API documentation.
"""

EFFECTS = {'freshdesk_post_agents_by_id_api_keys': 'Creates a new API key for the agent; the answer carries the new key. Undo: revoke it with freshdesk_delete_agents_by_id_api_keys_by_api_key_id.',
 'freshdesk_post_agents_by_id_api_keys_by_api_key_id_rotate': 'Completes the rotation of one API key: the new key becomes the only valid one and the old key stops working. Cannot be undone.',
 'freshdesk_delete_admin_groups_by_id': 'Deletes the group; tickets assigned to it become unassigned. NOT recoverable.',
 'freshdesk_delete_admin_skills_by_id': 'Deletes the skill; skill-based assignment rules that use it stop matching. NOT recoverable.',
 'freshdesk_delete_admin_ticket_fields_by_id': 'Deletes the ticket field and ALL its values on every ticket. NOT recoverable.',
 'freshdesk_delete_admin_ticket_fields_by_id_sections_by_s_d7eb4f': 'Deletes the section of a ticket field. NOT recoverable.',
 'freshdesk_delete_agents_by_id': 'Deactivates and removes the agent (frees the license); tickets stay. NOT recoverable through this API.',
 'freshdesk_delete_agents_by_id_api_keys_by_api_key_id': 'Revokes one API key of an agent; every integration that uses it stops working. '
                                                         'NOT recoverable.',
 'freshdesk_delete_attachments_by_id': 'Deletes one attachment from its ticket, note or article. NOT recoverable.',
 'freshdesk_delete_automations_by_automation_type_id_rules_by_id': 'Deletes the automation rule. NOT recoverable.',
 'freshdesk_delete_collaboration_messages_by_id': 'Deletes one collaboration message. NOT recoverable.',
 'freshdesk_delete_collaboration_threads_by_id': 'Deletes the collaboration thread with its messages. NOT recoverable.',
 'freshdesk_delete_companies_by_id': 'Deletes the company; its contacts stay but lose the company link. NOT recoverable through this API.',
 'freshdesk_delete_company_fields_by_id': 'Deletes the company field and ALL its values on every company. NOT recoverable.',
 'freshdesk_delete_contact_fields_by_id': 'Deletes the contact field and ALL its values on every contact. NOT recoverable.',
 'freshdesk_delete_contacts_by_id': 'Soft-deletes the contact (moves to trash); restorable with freshdesk_put_contacts_by_id_restore.',
 'freshdesk_delete_contacts_by_id_hard_delete': 'PERMANENTLY deletes the contact (it must be soft-deleted first; force=true skips that). '
                                                'NOT recoverable; their tickets lose the requester.',
 'freshdesk_delete_conversations_by_id': 'Deletes the reply or note. NOT recoverable through this API.',
 'freshdesk_delete_custom_objects_schemas_by_schema_id_rec_395791': 'Deletes one custom object record. NOT recoverable.',
 'freshdesk_delete_discussions_categories_by_id': 'Deletes the discussion category with its forums, topics and comments. NOT recoverable.',
 'freshdesk_delete_discussions_comments_by_id': 'Deletes one comment. NOT recoverable.',
 'freshdesk_delete_discussions_forums_by_forum_id_follow': 'Changes: stops the calling user following the forum. Undo: '
                                                           'freshdesk_post_discussions_forums_by_id_follow.',
 'freshdesk_delete_discussions_forums_by_id': 'Deletes the forum with its topics and comments. NOT recoverable.',
 'freshdesk_delete_discussions_topics_by_id': 'Deletes the topic with its comments. NOT recoverable.',
 'freshdesk_delete_discussions_topics_by_topic_id_follow': 'Changes: stops the calling user following the topic. Undo: '
                                                           'freshdesk_post_discussions_topics_by_id_follow.',
 'freshdesk_delete_email_mailboxes_by_id': 'Deletes the support mailbox; mail sent to it no longer creates tickets. NOT recoverable.',
 'freshdesk_delete_groups_by_id': 'Deletes the group; tickets assigned to it become unassigned. NOT recoverable.',
 'freshdesk_delete_solutions_articles_by_id': 'Deletes the solution article. NOT recoverable.',
 'freshdesk_delete_solutions_categories_by_id': 'Deletes the solution category with its folders and articles (the public knowledge base '
                                                'loses them). NOT recoverable.',
 'freshdesk_delete_solutions_folders_by_id': 'Deletes the solution folder with its articles. NOT recoverable.',
 'freshdesk_delete_ticket_forms_by_form_id_fields_by_field_id': 'Removes the field from the form (the field itself stays). Undo: put it '
                                                                'back with freshdesk_put_ticket_forms_by_form_id_fields_by_field_id.',
 'freshdesk_delete_ticket_forms_by_id': 'Deletes the ticket form; tickets created with it keep their data. NOT recoverable.',
 'freshdesk_delete_tickets_archived_by_id': 'Permanently deletes an archived ticket. NOT recoverable.',
 'freshdesk_delete_tickets_by_id': 'Moves the ticket to trash (soft delete); restorable with freshdesk_put_tickets_by_id_restore until '
                                   'Freshdesk purges the trash.',
 'freshdesk_delete_tickets_by_id_accesses': "Removes the given agents or groups from the ticket's access list. Undo: "
                                            'freshdesk_post_tickets_by_id_accesses.',
 'freshdesk_delete_tickets_by_id_summary': 'Deletes the ticket summary. NOT recoverable.',
 'freshdesk_delete_time_entries_by_id': 'Deletes the time entry. NOT recoverable.',
 'freshdesk_get_account': 'Returns account details: name, plan, domains, contact data of the account owner. Reads only; nothing is '
                          'changed.',
 'freshdesk_get_agents': 'Returns agents (names, emails, roles: personal data). Reads only; nothing is changed.',
 'freshdesk_get_agents_autocomplete': 'Returns agents (names, emails, roles: personal data). Reads only; nothing is changed.',
 'freshdesk_get_agents_by_id': 'Returns agents (names, emails, roles: personal data). Reads only; nothing is changed.',
 'freshdesk_get_agents_by_id_api_keys': "Returns the metadata of an agent's API keys (id, status, dates); the key values are withheld. Reads only; nothing is changed.",
 'freshdesk_get_agents_by_id_api_keys_by_api_key_id': 'Returns the metadata of one API key of an agent (id, status, dates); the key value is withheld. Reads only; nothing is changed.',
 'freshdesk_get_agents_by_id_availability': 'Returns agents (names, emails, roles: personal data). Reads only; nothing is changed.',
 'freshdesk_get_agents_me': 'Returns agents (names, emails, roles: personal data). Reads only; nothing is changed.',
 'freshdesk_get_audit_log_export_by_id': 'Returns the state of an export job and its download link; the file holds customer data. Reads '
                                         'only; nothing is changed.',
 'freshdesk_get_automations_by_automation_type_id_rules': 'Returns automation rules (conditions and actions; may contain email addresses '
                                                          'and text). Reads only; nothing is changed.',
 'freshdesk_get_automations_by_automation_type_id_rules_by_id': 'Returns automation rules (conditions and actions; may contain email '
                                                                'addresses and text). Reads only; nothing is changed.',
 'freshdesk_get_channels_outbound_messages_by_message_id': 'Returns the delivery state of an outbound message. Reads only; nothing is '
                                                           'changed.',
 'freshdesk_get_collaboration_messages_by_id': 'Returns collaboration thread messages (internal discussion text). Reads only; nothing is '
                                               'changed.',
 'freshdesk_get_collaboration_messages_by_id_generate_quote': 'Returns collaboration thread messages (internal discussion text). Reads '
                                                              'only; nothing is changed.',
 'freshdesk_get_collaboration_threads_by_id': 'Returns collaboration thread messages (internal discussion text). Reads only; nothing is '
                                              'changed.',
 'freshdesk_get_companies_export_by_id': 'Returns the state of an export job and its download link; the file holds customer data. Reads '
                                         'only; nothing is changed.',
 'freshdesk_get_companies_imports': 'Returns import jobs (file names, counts, errors). Reads only; nothing is changed.',
 'freshdesk_get_companies_imports_by_id': 'Returns import jobs (file names, counts, errors). Reads only; nothing is changed.',
 'freshdesk_get_contacts': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads only; '
                           'nothing is changed.',
 'freshdesk_get_contacts_autocomplete': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads '
                                        'only; nothing is changed.',
 'freshdesk_get_contacts_by_id': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads only; '
                                 'nothing is changed.',
 'freshdesk_get_contacts_export_by_id': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads '
                                        'only; nothing is changed.',
 'freshdesk_get_contacts_imports': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads '
                                   'only; nothing is changed.',
 'freshdesk_get_contacts_imports_by_id': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. '
                                         'Reads only; nothing is changed.',
 'freshdesk_get_custom_objects_schemas_by_schema_id_record_2801b8': 'Returns custom object records (free-form business data). Custom '
                                                                    'fields are withheld. Reads only; nothing is changed.',
 'freshdesk_get_custom_objects_schemas_by_schema_id_records': 'Returns custom object records (free-form business data). Custom fields are '
                                                              'withheld. Reads only; nothing is changed.',
 'freshdesk_get_custom_objects_schemas_by_schema_id_records_count': 'Returns custom object records (free-form business data). Custom '
                                                                    'fields are withheld. Reads only; nothing is changed.',
 'freshdesk_get_customer_satisfaction_surveys': "Returns customers' ratings and free-text feedback with who gave them. Reads only; nothing "
                                                'is changed.',
 'freshdesk_get_customer_satisfaction_surveys_by_survey_id_41457b': "Returns customers' ratings and free-text feedback with who gave them. "
                                                                    'Reads only; nothing is changed.',
 'freshdesk_get_email_configs': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. Reads only; '
                                'nothing is changed.',
 'freshdesk_get_email_configs_by_id': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. Reads '
                                      'only; nothing is changed.',
 'freshdesk_get_email_mailboxes': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. Reads only; '
                                  'nothing is changed.',
 'freshdesk_get_email_mailboxes_by_id': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. Reads '
                                        'only; nothing is changed.',
 'freshdesk_get_email_settings': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. Reads only; '
                                 'nothing is changed.',
 'freshdesk_get_notifications_email_bcc': 'Returns support mailbox and email settings (addresses, routing); credentials are withheld. '
                                          'Reads only; nothing is changed.',
 'freshdesk_get_scenario_automations': 'Returns automation rules (conditions and actions; may contain email addresses and text). Reads '
                                       'only; nothing is changed.',
 'freshdesk_get_search_contacts': 'Returns contacts (names, emails, phone numbers: personal data). Custom fields are withheld. Reads only; '
                                  'nothing is changed.',
 'freshdesk_get_search_tickets': 'Returns tickets (subject, requester, description with customer text). Custom fields are withheld. Reads '
                                 'only; nothing is changed.',
 'freshdesk_get_settings_helpdesk': 'Returns helpdesk-wide settings. Reads only; nothing is changed.',
 'freshdesk_get_surveys_satisfaction_ratings': "Returns customers' ratings and free-text feedback with who gave them. Reads only; nothing "
                                               'is changed.',
 'freshdesk_get_tickets': 'Returns tickets (subject, requester, description with customer text). Custom fields are withheld. Reads only; '
                          'nothing is changed.',
 'freshdesk_get_tickets_archived_by_id': 'Returns tickets (subject, requester, description with customer text). Custom fields are '
                                         'withheld. Reads only; nothing is changed.',
 'freshdesk_get_tickets_archived_by_id_conversations': 'Returns the message text of ticket conversations (customer and agent emails, '
                                                       'private notes). Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id': 'Returns tickets (subject, requester, description with customer text). Custom fields are withheld. Reads '
                                'only; nothing is changed.',
 'freshdesk_get_tickets_by_id_accesses': 'Returns tickets (subject, requester, description with customer text). Custom fields are '
                                         'withheld. Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id_associated_tickets': 'Returns tickets (subject, requester, description with customer text). Custom fields '
                                                   'are withheld. Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id_conversations': 'Returns the message text of ticket conversations (customer and agent emails, private '
                                              'notes). Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id_prime_association': 'Returns tickets (subject, requester, description with customer text). Custom fields are '
                                                  'withheld. Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id_summary': 'Returns the ticket summary text written by agents. Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_id_time_entries': "Returns agents' time entries (who worked how long, billing flags). Reads only; nothing is "
                                             'changed.',
 'freshdesk_get_tickets_by_id_watchers': 'Returns tickets (subject, requester, description with customer text). Custom fields are '
                                         'withheld. Reads only; nothing is changed.',
 'freshdesk_get_tickets_by_ticket_id_satisfaction_ratings': "Returns customers' ratings and free-text feedback with who gave them. Reads "
                                                            'only; nothing is changed.',
 'freshdesk_patch_admin_groups_by_id_agents': 'Changes: adds or removes agents of the group (changes ticket assignment). Undo: send the '
                                              'opposite change.',
 'freshdesk_patch_agents_by_id_api_keys_by_api_key_id': 'Changes: enables or disables one API key of an agent (a disabled key stops '
                                                        'working for integrations). Undo: send the old value.',
 'freshdesk_patch_tickets_by_id_accesses': 'Changes: replaces/updates who can access the ticket. Undo: send the old list.',
 'freshdesk_post_account_export': 'Changes: starts an export of account data (tickets etc.); the finished job gives a download link. '
                                  'Nothing in Freshdesk data changes; the file holds customer data.',
 'freshdesk_post_admin_groups': 'Changes: creates a group (with automatic assignment settings). Undo: freshdesk_delete_admin_groups_by_id.',
 'freshdesk_post_admin_skills': 'Changes: create a Skill (creates a new skill). Undo: delete it if a delete tool exists for it, otherwise '
                                'in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_admin_ticket_fields': 'Changes: create a Ticket Field (creates a new ticket field). Undo: delete it if a delete tool '
                                       'exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_admin_ticket_fields_by_id_sections': 'Changes: create a Section (creates a new ticket field section). Undo: delete it if '
                                                      'a delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in the '
                                                      'answer.',
 'freshdesk_post_agents': 'Changes: creates an agent (uses a license) and EMAILS an invitation. Undo: freshdesk_delete_agents_by_id. Keep '
                          'the id in the answer.',
 'freshdesk_post_agents_bulk': 'Changes: creates MANY agents (licenses) and emails invitations, in a background job. Undo: delete each '
                               'agent.',
 'freshdesk_post_audit_log_export': 'Changes: starts an export of the audit log; the finished job gives a download link. Nothing in '
                                    'Freshdesk data changes.',
 'freshdesk_post_automations_by_automation_type_id_rules': 'Changes: creates an automation rule that runs on tickets at once (can change, '
                                                           'assign, close or email). Undo: '
                                                           'freshdesk_delete_automations_by_automation_type_id_rules_by_id.',
 'freshdesk_post_canned_response_folders': 'Changes: create Folder (creates a new canned response folder). Undo: delete it if a delete '
                                           'tool exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_canned_responses': 'Changes: create a canned response (creates a new canned response). Undo: delete it if a delete tool '
                                    'exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_canned_responses_bulk': 'Changes: creates MANY canned responses at once. Undo: delete each (no delete tool here; use the '
                                         'Freshdesk admin).',
 'freshdesk_post_channels_outbound_messages': 'Changes: SENDS an outbound message (e.g. WhatsApp) to a customer now. Freshdesk emails the '
                                              'customer; an email cannot be recalled. The answer holds a message id for '
                                              'freshdesk_get_channels_outbound_messages_by_message_id.',
 'freshdesk_post_collaboration_messages': 'Changes: posts a message in a collaboration thread; mentioned users are notified. Undo: '
                                          'freshdesk_delete_collaboration_messages_by_id.',
 'freshdesk_post_collaboration_threads': 'Changes: create a thread (creates a new collaboration thread). Undo: delete it if a delete tool '
                                         'exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_companies': 'Changes: creates a company. Undo: freshdesk_delete_companies_by_id. The answer holds the company; keep its '
                             'id.',
 'freshdesk_post_companies_export': 'Changes: starts an export job of companies; the finished job gives a download link '
                                    '(freshdesk_get_companies_export_by_id). Nothing in Freshdesk data changes.',
 'freshdesk_post_companies_imports': 'Changes: imports companies from the CSV you send in a background job: creates or UPDATES many '
                                     'companies. Not undoable in one step; cancel a running import with '
                                     'freshdesk_put_companies_imports_by_id_cancel.',
 'freshdesk_post_company_fields': 'Changes: create a company field (creates a new company field). Undo: delete it if a delete tool exists '
                                  'for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_contact_activities': "Changes: records an activity on a contact's timeline. Not undoable through this API.",
 'freshdesk_post_contact_fields': 'Changes: create a contact field (creates a new contact field). Undo: delete it if a delete tool exists '
                                  'for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_contacts': 'Changes: creates a contact (portal user); may send an activation email if the account does so. Undo: '
                            'freshdesk_delete_contacts_by_id. The answer holds the contact; keep its id.',
 'freshdesk_post_contacts_export': 'Changes: starts an export job of contacts (all personal data you ask for); the finished job gives a '
                                   'download link (freshdesk_get_contacts_export_by_id). Nothing is changed in Freshdesk data.',
 'freshdesk_post_contacts_imports': 'Changes: imports contacts from the CSV you send in a background job: creates or UPDATES many '
                                    'contacts. Not undoable in one step; cancel a running import with '
                                    'freshdesk_put_contacts_imports_by_id_cancel.',
 'freshdesk_post_contacts_merge': 'Changes: merges contacts into one primary contact; the others are removed. NOT undoable through this '
                                  'API.',
 'freshdesk_post_custom_objects_schemas_by_schema_id_records': 'Changes: create A Record (creates a new custom object record). Undo: '
                                                               'delete it if a delete tool exists for it, otherwise in the Freshdesk '
                                                               'admin. Keep the id in the answer.',
 'freshdesk_post_customer_satisfaction_surveys_by_survey_i_76a763': 'Changes: records a survey response on behalf of a customer. Not '
                                                                    'undoable through this API.',
 'freshdesk_post_discussions_categories': 'Changes: create a Forum Category (creates a new discussion category). Undo: delete it if a '
                                          'delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_discussions_categories_by_category_id_forums': 'Changes: create A Forum (creates a new discussion category). Undo: delete '
                                                                'it if a delete tool exists for it, otherwise in the Freshdesk admin. Keep '
                                                                'the id in the answer.',
 'freshdesk_post_discussions_forums_by_forum_id_topics': 'Changes: create a Topic (creates a new discussion forum). Undo: delete it if a '
                                                         'delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in the '
                                                         'answer.',
 'freshdesk_post_discussions_forums_by_id_follow': 'Changes: the calling user starts following the forum. Undo: '
                                                   'freshdesk_delete_discussions_forums_by_forum_id_follow.',
 'freshdesk_post_discussions_topics_by_id_follow': 'Changes: the calling user starts following the topic. Undo: '
                                                   'freshdesk_delete_discussions_topics_by_topic_id_follow.',
 'freshdesk_post_discussions_topics_by_topic_id_comments': 'Changes: create A Comment (creates a new discussion topic). Undo: delete it if '
                                                           'a delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in '
                                                           'the answer.',
 'freshdesk_post_email_mailboxes': 'Changes: creates a support mailbox (an email address that creates tickets) and may need its '
                                   'credentials in the body. Undo: freshdesk_delete_email_mailboxes_by_id.',
 'freshdesk_post_groups': 'Changes: creates a group. Undo: freshdesk_delete_groups_by_id.',
 'freshdesk_post_sla_policies': 'Changes: creates an SLA policy (due dates of matching tickets change). Undo: delete it in the Freshdesk '
                                'admin (no delete tool here).',
 'freshdesk_post_solutions_articles_by_id_by_language_code': 'Changes: create a Solution Article (creates a new solution article). Undo: '
                                                             'delete it if a delete tool exists for it, otherwise in the Freshdesk admin. '
                                                             'Keep the id in the answer.',
 'freshdesk_post_solutions_categories': 'Changes: create a Solution Category (creates a new solution category). Undo: delete it if a '
                                        'delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_solutions_categories_by_id_by_language_code': 'Changes: create a Solution Category (creates a new solution category). '
                                                               'Undo: delete it if a delete tool exists for it, otherwise in the Freshdesk '
                                                               'admin. Keep the id in the answer.',
 'freshdesk_post_solutions_categories_by_id_folders': 'Changes: create a Solution Folder (creates a new solution category). Undo: delete '
                                                      'it if a delete tool exists for it, otherwise in the Freshdesk admin. Keep the id in '
                                                      'the answer.',
 'freshdesk_post_solutions_folders_by_id_articles': 'Changes: creates an article in the folder; status=2 publishes it to the public '
                                                    'knowledge base. Undo: freshdesk_delete_solutions_articles_by_id.',
 'freshdesk_post_solutions_folders_by_id_by_language_code': 'Changes: create a Solution Folder (creates a new solution folder). Undo: '
                                                            'delete it if a delete tool exists for it, otherwise in the Freshdesk admin. '
                                                            'Keep the id in the answer.',
 'freshdesk_post_ticket_forms': 'Changes: create a Ticket Form (creates a new ticket form). Undo: delete it if a delete tool exists for '
                                'it, otherwise in the Freshdesk admin. Keep the id in the answer.',
 'freshdesk_post_ticket_forms_by_id_clone': 'Changes: creates a copy of a ticket form. Undo: freshdesk_delete_ticket_forms_by_id.',
 'freshdesk_post_tickets': 'Changes: creates a ticket (and the requester contact if the email is new); automations and requester '
                           'notification emails may fire. Undo: delete it (goes to trash, restorable). The answer holds the ticket; keep '
                           'its id.',
 'freshdesk_post_tickets_bulk_delete': 'Changes: moves MANY tickets to trash in a background job (job id in the answer). Restorable one by '
                                       'one with freshdesk_put_tickets_by_id_restore.',
 'freshdesk_post_tickets_bulk_update': 'Changes: applies the same property changes (and optionally a reply) to MANY tickets in one '
                                       'background job; the answer gives a job id (check freshdesk_get_jobs_by_id). A reply is emailed to '
                                       'every requester. Not undoable in one step; restore values per ticket.',
 'freshdesk_post_tickets_by_id_accesses': 'Changes: gives the listed agents or groups access to the ticket (ticket sharing). Undo: '
                                          'freshdesk_delete_tickets_by_id_accesses.',
 'freshdesk_post_tickets_by_id_forward': 'Changes: EMAILS the ticket (with its conversation) to the addresses you give and adds a forward '
                                         'note. Freshdesk emails the customer; an email cannot be recalled.',
 'freshdesk_post_tickets_by_id_reply': 'Changes: adds a public reply and EMAILS it to the requester and cc addresses. Freshdesk emails the '
                                       'customer; an email cannot be recalled. Undo: freshdesk_delete_conversations_by_id removes the '
                                       'reply from the ticket, but the email stays sent.',
 'freshdesk_post_tickets_by_id_reply_to_forward': 'Changes: sends a reply on a forward thread to the addresses you give and adds a note. '
                                                  'Freshdesk emails the customer; an email cannot be recalled.',
 'freshdesk_post_tickets_by_id_watch': 'Changes: adds a watcher to the ticket (default: the calling agent). Undo: '
                                       'freshdesk_put_tickets_by_id_unwatch.',
 'freshdesk_post_tickets_by_ticket_id_notes': 'Changes: adds a note; private=false (or incoming=true) makes it visible and notifies the '
                                              'customer or the notify_emails you list. Undo: delete it with '
                                              'freshdesk_delete_conversations_by_id (sent emails stay sent).',
 'freshdesk_post_tickets_by_ticket_id_satisfaction_ratings': 'Changes: records a satisfaction rating for the ticket on behalf of the '
                                                             'customer. Not undoable through this API (a new rating replaces it).',
 'freshdesk_post_tickets_by_ticket_id_time_entries': 'Changes: adds a time entry (or starts a timer) on the ticket; affects billing '
                                                     'reports. Undo: freshdesk_delete_time_entries_by_id.',
 'freshdesk_post_tickets_outbound_email': 'Changes: creates a ticket and EMAILS the customer from a support address now. Freshdesk emails '
                                          'the customer; an email cannot be recalled. Undo: delete the ticket (the email stays sent).',
 'freshdesk_put_admin_groups_by_id': 'Changes: only the fields you send on one group. Undo: send the old values.',
 'freshdesk_put_admin_skills_by_id': 'Changes: only the fields you send on one skill. Undo: send the old values.',
 'freshdesk_put_admin_ticket_fields_by_id': 'Changes: only the fields you send on one ticket field. Undo: send the old values.',
 'freshdesk_put_admin_ticket_fields_by_id_sections_by_section_id': 'Changes: only the fields you send on one ticket field section. Undo: '
                                                                   'send the old values.',
 'freshdesk_put_agents_by_id': 'Changes: only the fields you send on one agent: role, groups, ticket scope, occupation (can raise helpdesk '
                               'privileges). Undo: send the old values.',
 'freshdesk_put_agents_by_id_availability': "Changes: sets the agent's availability for ticket assignment (round robin). Undo: send the "
                                            'old value.',
 'freshdesk_put_agents_update_multiple': 'Changes: role, groups or other settings of MANY agents in one call (can raise privileges). Undo: '
                                         'send the old values per agent.',
 'freshdesk_put_automations_by_automation_type_id_rules_by_id': 'Changes: an automation rule that acts on tickets (conditions and actions '
                                                                'are replaced as sent). Undo: send the old rule.',
 'freshdesk_put_canned_response_folders_by_id': 'Changes: only the fields you send on one canned response folder. Undo: send the old '
                                                'values.',
 'freshdesk_put_canned_responses_by_id': 'Changes: only the fields you send on one canned response. Undo: send the old values.',
 'freshdesk_put_collaboration_messages_by_id': 'Changes: the text of one collaboration message. Undo: send the old text.',
 'freshdesk_put_collaboration_threads_by_id': 'Changes: only the fields you send on one collaboration thread. Undo: send the old values.',
 'freshdesk_put_companies_by_id': 'Changes: only the fields you send on one company (domains are replaced as sent). Undo: send the old '
                                  'values.',
 'freshdesk_put_companies_imports_by_id_cancel': 'Changes: stops a running company import; rows already imported stay. Not undoable.',
 'freshdesk_put_company_fields_by_id': 'Changes: only the fields you send on one company field. Undo: send the old values.',
 'freshdesk_put_contact_fields_by_id': 'Changes: only the fields you send on one contact field. Undo: send the old values.',
 'freshdesk_put_contacts_by_id': 'Changes: only the fields you send on one contact (email, phone, company, tags...). Undo: send the old '
                                 'values.',
 'freshdesk_put_contacts_by_id_make_agent': 'Changes: turns the contact into an AGENT (uses a license, grants helpdesk access, may send an '
                                            'invite). Not undoable through this API; delete the agent in the Freshdesk admin.',
 'freshdesk_put_contacts_by_id_restore': 'Changes: brings a trashed contact back. Undo: delete it again.',
 'freshdesk_put_contacts_by_id_send_invite': 'Changes: EMAILS an activation invitation to the contact now. Freshdesk emails the customer; '
                                             'an email cannot be recalled.',
 'freshdesk_put_contacts_imports_by_id_cancel': 'Changes: stops a running contact import; rows already imported stay. Not undoable.',
 'freshdesk_put_conversations_by_id': 'Changes: the body of a NOTE (replies cannot be edited). Undo: send the old text.',
 'freshdesk_put_custom_objects_schemas_by_schema_id_record_7ef80d': 'Changes: only the fields you send on one custom object record. Undo: '
                                                                    'send the old values.',
 'freshdesk_put_discussions_categories_by_id': 'Changes: only the fields you send on one discussion category. Undo: send the old values.',
 'freshdesk_put_discussions_comments_by_id': 'Changes: only the fields you send on one discussion comment. Undo: send the old values.',
 'freshdesk_put_discussions_forums_by_id': 'Changes: only the fields you send on one discussion forum. Undo: send the old values.',
 'freshdesk_put_discussions_topics_by_id': 'Changes: only the fields you send on one discussion topic. Undo: send the old values.',
 'freshdesk_put_email_mailboxes_by_id': 'Changes: settings of a support mailbox (incoming and outgoing mail routing). A wrong value stops '
                                        'ticket creation by email. Undo: send the old values.',
 'freshdesk_put_email_settings': 'Changes: account-wide email settings (e.g. who customers can reply to, requester notifications). Affects '
                                 'every ticket. Undo: send the old values.',
 'freshdesk_put_groups_by_id': 'Changes: only the fields you send on one group. Undo: send the old values.',
 'freshdesk_put_notifications_email_bcc': 'Changes: the account-wide BCC list: a copy of EVERY outgoing ticket email goes to these '
                                          'addresses (a privacy risk if set wrongly). Undo: send the old list.',
 'freshdesk_put_sla_policies_by_id': 'Changes: an SLA policy (due times and rules; affects matching tickets). Undo: send the old values.',
 'freshdesk_put_solutions_articles_by_id': "Changes: the article's status, folder or properties; status=2 PUBLISHES it to the public "
                                           'knowledge base. Undo: send the old values.',
 'freshdesk_put_solutions_articles_by_id_by_language_code': 'Changes: the translation (title, text, status) of an article; status=2 '
                                                            'publishes it. Undo: send the old values.',
 'freshdesk_put_solutions_categories_by_id': 'Changes: only the fields you send on one solution category. Undo: send the old values.',
 'freshdesk_put_solutions_categories_by_id_by_language_code': 'Changes: only the fields you send on one solution category. Undo: send the '
                                                              'old values.',
 'freshdesk_put_solutions_folders_by_id': 'Changes: only the fields you send on one solution folder. Undo: send the old values.',
 'freshdesk_put_solutions_folders_by_id_by_language_code': 'Changes: only the fields you send on one solution folder. Undo: send the old '
                                                           'values.',
 'freshdesk_put_ticket_forms_by_form_id_fields_by_field_id': 'Changes: how one field appears on a ticket form (position, required...). '
                                                             'Undo: send the old values.',
 'freshdesk_put_ticket_forms_by_id': 'Changes: only the fields you send on one ticket form. Undo: send the old values.',
 'freshdesk_put_tickets_bulk_unwatch': 'Changes: removes a watcher from MANY tickets in a background job. Undo: '
                                       'freshdesk_put_tickets_bulk_watch.',
 'freshdesk_put_tickets_bulk_watch': 'Changes: adds a watcher to MANY tickets in a background job. Undo: '
                                     'freshdesk_put_tickets_bulk_unwatch.',
 'freshdesk_put_tickets_by_id': 'Changes: only the fields you send on one ticket (status, priority, assignee, group, tags...; '
                                'custom_fields and tags are replaced as sent). May fire automations and notifications. Undo: send the old '
                                'values.',
 'freshdesk_put_tickets_by_id_restore': 'Changes: brings a trashed ticket back. Undo: delete it again.',
 'freshdesk_put_tickets_by_id_summary': "Changes: sets or replaces the ticket's summary text. Undo: send the old text.",
 'freshdesk_put_tickets_by_id_unwatch': "Changes: removes the calling agent from the ticket's watchers. Undo: "
                                        'freshdesk_post_tickets_by_id_watch.',
 'freshdesk_put_tickets_merge': 'Changes: merges secondary tickets into a primary one; the secondaries are closed and their conversations '
                                'moved. NOT undoable through this API.',
 'freshdesk_put_time_entries_by_id': 'Changes: only the fields you send on one time entry. Undo: send the old values.',
 'freshdesk_put_time_entries_by_time_entry_id_toggle_timer': 'Changes: starts or stops the timer of a time entry (flips its state). Undo: '
                                                             'call again.'}

# These two tools return a new API key in plain text; only their own answer carries it (never logged, never in errors).
PLAIN_SECRET_TOOLS = frozenset({"freshdesk_post_agents_by_id_api_keys", "freshdesk_post_agents_by_id_api_keys_by_api_key_id_rotate"})
NEVER_SERVED = frozenset()


def describe(op):
    if op["name"] in PLAIN_SECRET_TOOLS:
        return "Returns a password / secret in plain text: the agent's API key. " + (op["summary"] or "")
    return op["summary"]

# paging cursor of the custom object records list; not a secret
KEEP_KEYS = ("next_token",)
