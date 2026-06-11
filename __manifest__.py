# -*- coding: utf-8 -*-
{
    'name': 'Anniversary Reminder',
    'version': '1.0.0',
    'summary': 'Track anniversaries and send automatic reminders',
    'description': """
        Anniversary Reminder
        ====================
        Store marriage anniversaries, compute years married, and run a daily
        cron job to flag today's anniversaries. Prepared for future email
        notifications via mail templates.
    """,
    'author': 'Md Mahbubul Hasan',
    'website': 'https://erp23.com',
    'category': 'Human Resources',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'data/anniversary_reminder_cron.xml',
        'views/anniversary_reminder_views.xml',
        'views/anniversary_reminder_menus.xml',
    ],
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}
