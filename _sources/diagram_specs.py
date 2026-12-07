"""Diagrams used in the reports.  A report places one with  \\diagram{key}{Caption}.

Each entry: key -> (layout, [args], {options}); layouts are in ../diagrams.py.
"""

SPECS = {
    # ------------------------------------------------------------ Ali Matloob
    "ali_org": ("tree", [(
        "State Life Principal Office, Karachi", [
            ("Zonal Office, Mirpur Zone", [
                ("Area Office 2271, Kotli\nArea Manager", [
                    ("Sales Managers / Sales Officers", [("Sales Representatives (Agents)", [])]),
                    ("Office Staff", [("Records, Receipts and Correspondence", [])]),
                    ("Intern (HRM)", [("Field Force Records and Client Desk", [])]),
                ]),
            ]),
        ])]),
    "ali_hrcycle": ("cycle", [[
        "Recruitment of sales representatives",
        "Orientation and product training",
        "Field work and client meetings",
        "Performance review: new business and persistency",
        "Commission, awards and recognition",
        "Retention and new referrals",
    ], "Field Force\nHR Cycle"]),
    "ali_gantt": ("gantt", [[
        ("Orientation and office procedures", 1, 1),
        ("Study of products and proposals", 2, 2),
        ("Field force records", 3, 3),
        ("Recruitment documentation", 4, 4),
        ("Business and attendance reports", 5, 5),
        ("Customer and policyholder service", 6, 6),
        ("Training and motivation meetings", 7, 7),
        ("Review and handover", 8, 8),
        ("Daily office support and filing", 1, 8),
    ], 8, ["6 Jul", "13 Jul", "20 Jul", "27 Jul", "3 Aug", "10 Aug", "17 Aug", "24 Aug"]]),
    "ali_recruit": ("flow", [[
        "Candidate identified through referral",
        "Documents collected (CNIC, certificates, photos)",
        "Application form completed with candidate",
        "Discussion with the Area Manager",
        "Document checklist verified",
        "Appointment and agency code issued",
        "Orientation on company and products",
        "On-the-job training with Sales Officer",
    ]], {"per_row": 4}),
    "ali_client": ("flow", [[
        "Walk-in client or policyholder",
        "Welcome and note the query",
        "Answer basic queries: plans, due dates, documents",
        "Refer loan, surrender or claim cases to officer",
        "Check that required documents are complete",
        "Case processed and client followed up",
    ]], {"per_row": 3}),

    # ------------------------------------------------------------ Hassan Nisar
    "hn_org": ("tree", [(
        "Director\nMr. Ahmed Suleman", [
            ("Sales and Customer Service", []),
            ("Operations and Dispatch", []),
            ("Marketing", []),
            ("HR and Administration", [("HR Intern", [])]),
        ])]),
    "hn_lifecycle": ("cycle", [[
        "Recruitment and selection",
        "Onboarding and orientation",
        "Personnel records and attendance",
        "Payroll documentation and leave",
        "Performance management",
        "Engagement and retention",
    ], "Employee\nLife Cycle"]),
    "hn_gantt": ("gantt", [[
        ("Orientation and records review", 1, 1),
        ("CV screening and shortlisting", 2, 2),
        ("Interview scheduling and coordination", 2, 3),
        ("Personnel files and attendance", 3, 5),
        ("Onboarding of new hires", 4, 4),
        ("Payroll and leave records", 5, 5),
        ("Performance and engagement support", 6, 6),
    ], 6, ["6 Jul", "13 Jul", "20 Jul", "27 Jul", "3 Aug", "10 Aug"]]),
    "hn_recruit": ("flow", [[
        "Vacancy and job requirements agreed",
        "CVs received from applicants",
        "Screening against must-have checklist",
        "Shortlist sent to the Director",
        "Interviews scheduled and candidates reminded",
        "Interviews held",
        "Selection decision",
        "Candidates informed; offer made",
    ]], {"per_row": 4}),
    "hn_onboard": ("flow", [[
        "Offer accepted",
        "Joining documents collected",
        "Personnel file created",
        "Introduction to the team",
        "Rules, timings and policies explained",
        "Added to attendance register",
    ]], {"per_row": 3}),
    "hn_payroll": ("flow", [[
        "Daily attendance recorded",
        "Leave requests received",
        "Leave checked against balance",
        "Month-end attendance reconciliation",
        "Attendance and leave summary prepared",
        "Director review; salaries processed",
    ]], {"per_row": 3}),

    # ------------------------------------------------------------ Mudassir
    "md_comm": ("flow", [[
        "Activities of the Armed Forces",
        "ISPR verifies and prepares the message",
        "Press release, briefing, social media",
        "Media: print, TV and digital",
        "Public",
    ]], {"per_row": 5, "numbered": False, "feedback": "Media monitoring and response to misinformation"}),
    "md_gantt": ("gantt", [[
        ("Registration and orientation", 1, 1),
        ("Public relations and media sessions", 2, 2),
        ("National awareness sessions", 3, 3),
        ("Digital media and misinformation", 4, 4),
        ("Group assignment and research", 5, 5),
        ("Presentations and closing", 6, 6),
        ("Discussions and Q&A with speakers", 1, 6),
    ], 6, ["29 Jul", "3 Aug", "10 Aug", "17 Aug", "24 Aug", "31 Aug"]]),
    "md_factcheck": ("flow", [[
        "Information seen online",
        "Who posted it? Check the source",
        "Cross-check with official and reliable sources",
        "Check date and context",
        "Decide: share only if verified; otherwise do not share and report if harmful",
    ]], {"per_row": 3}),
    "md_group": ("flow", [[
        "Topic assigned to the group",
        "Plan and divide tasks",
        "Research from reliable sources",
        "Combine and fact-check findings",
        "Write the group report",
        "Prepare presentation slides",
        "Rehearse as a team",
        "Present to the panel and take feedback",
    ]], {"per_row": 4}),

    # ------------------------------------------------------------ Muhammad Tehseen
    "th_map": ("hub", ["ISPR Internship\nProgram", [
        "Lectures by experts",
        "Interaction with civil and military figures",
        "Public speaking workshops",
        "Fact-based discussions with students from all provinces",
        "Assignments",
        "Visits: Army Museum, PMA and a modern military hospital",
    ]]),
    "th_gantt": ("gantt", [[
        ("Orientation and introduction", 1, 1),
        ("Lectures and guest speakers", 1, 5),
        ("Public speaking workshops", 2, 4),
        ("Inter-provincial discussions", 2, 6),
        ("Visits to historical and military sites", 3, 4),
        ("Assignments", 4, 5),
        ("Presentations and closing", 6, 6),
    ], 6, ["29 Jul", "3 Aug", "10 Aug", "17 Aug", "24 Aug", "31 Aug"]]),
    "th_visits": ("converge", [[
        "Army Museum: history and heritage",
        "Pakistan Military Academy: training and discipline",
        "Modern military hospital: architecture and public service",
    ], "Understanding how a large institution is organized, planned and run"]),
    "th_culture": ("hub", ["Students from\nall over Pakistan", [
        "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan",
        "Gilgit-Baltistan", "Azad Jammu and Kashmir", "Islamabad",
    ]], {"inward": True, "bw": 500, "bh": 170}),
    "th_speaking": ("cycle", [[
        "Public speaking workshop",
        "Practice in group discussions",
        "Feedback from speakers and peers",
        "Better structure and delivery",
        "Best presentation at university (visiting faculty)",
        "More confidence for the next challenge",
    ], "Public Speaking\nGrowth"]),
    "th_event": ("flow", [[
        "Define the purpose of the event",
        "Plan schedule and assign roles",
        "Arrange venue and logistics",
        "Coordinate the team",
        "Run the event",
        "Review and improve next time",
    ]], {"per_row": 3}),

    # ------------------------------------------------------------ Hammad Shafi
    "hs_org": ("tree", [(
        "State Life Principal Office, Karachi", [
            ("Zonal Office, Mirpur Zone", [
                ("Area Office 2271, Kotli\nArea Manager", [
                    ("Sales Manager\nMr. Muhammad Irfan", [
                        ("Sales Officers and Sales Representatives", []),
                        ("Intern (Sales Department)", []),
                    ]),
                    ("Office Staff", [("Proposals, Receipts and Records", [])]),
                ]),
            ]),
        ])]),
    "hs_salescycle": ("cycle", [[
        "Prospecting and lead generation",
        "Approach and need analysis",
        "Plan presentation and illustration",
        "Proposal form and documents",
        "Medical, underwriting and policy issue",
        "Premium collection and renewals",
        "After-sales service and referrals",
    ], "Life Insurance\nSales Cycle"]),
    "hs_gantt": ("gantt", [[
        ("Orientation and office procedures", 1, 1),
        ("Study of plans and illustrations", 2, 2),
        ("Prospect list project", 3, 3),
        ("Field visits with sales officers", 4, 4),
        ("Proposal and new business documents", 5, 5),
        ("Sales data analysis and reports", 6, 7),
        ("Renewal and persistency follow-up", 7, 8),
        ("Customer awareness survey", 8, 8),
        ("Final report and handover", 9, 9),
        ("Daily desk support and client queries", 1, 9),
    ], 9, ["2 Mar", "9 Mar", "16 Mar", "23 Mar", "30 Mar", "6 Apr", "13 Apr", "20 Apr", "27 Apr"]]),
    "hs_prospect": ("flow", [[
        "Collect leads from referrals, policyholders and local contacts",
        "Enter details in one prospect sheet",
        "Remove duplicates and existing clients",
        "Group by need: children, savings, pension, protection",
        "Assign leads to sales officers",
        "Record result of each contact",
        "Follow up warm prospects",
        "Review conversion each week",
    ]], {"per_row": 4}),
    "hs_proposal": ("flow", [[
        "Client agrees to a plan",
        "Proposal form filled and signed",
        "Copies of CNIC, photos and nominee details attached",
        "Checklist verified at the desk",
        "First premium deposited and receipt issued",
        "Case sent for underwriting and policy issue",
    ]], {"per_row": 3}),
    "hs_analysis": ("converge", [[
        "Weekly business reports of sales officers",
        "Proposals submitted and policies issued",
        "First-year and renewal premium figures",
        "Premium due and lapse lists",
    ], "Monthly sales summary for the Sales Manager: business by officer, by plan and against target"]),
    "hs_renewal": ("flow", [[
        "Premium due list prepared",
        "Policyholders contacted by phone",
        "Reason for delay noted",
        "Reminder or visit by sales officer",
        "Premium paid or case escalated",
        "Persistency record updated",
    ]], {"per_row": 3}),

    # ------------------------------------------------------------ placeholder reports
    "bm_org": ("tree", [(
        "Head of Organization", [
            ("Head of Human Resources", [
                ("HR Officers", [("Intern (Recruitment and Policy)", [])]),
                ("Administration Staff", []),
            ]),
            ("Other Departments", [("Department Heads and Staff", [])]),
        ])]),
    "bm_recruit": ("flow", [[
        "Vacancy request from department",
        "Job analysis and job description",
        "Advertisement and sourcing",
        "Screening against criteria",
        "Interview and assessment",
        "Reference and document check",
        "Offer and appointment letter",
        "Onboarding and probation",
    ]], {"per_row": 4}),
    "bm_policy": ("cycle", [[
        "Identify policy gap",
        "Review existing practice",
        "Draft policy text",
        "Consult management",
        "Approve and communicate",
        "Monitor and revise",
    ], "HR Policy\nCycle"]),
    "bm_gantt": ("gantt", [[
        ("Orientation and HR procedures", 1, 1),
        ("Job analysis and job descriptions", 2, 3),
        ("Recruitment and screening", 3, 5),
        ("Interview coordination", 4, 5),
        ("Onboarding support", 5, 6),
        ("HR policy documentation", 6, 7),
        ("Final report and handover", 8, 8),
        ("Personnel records and filing", 1, 8),
    ], 8, ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6', 'Week 7', 'Week 8']]),
    "bq_org": ("tree", [(
        "Head of Organization", [
            ("Head of Human Resources", [
                ("HR Officers", [("Intern (Training and Performance)", [])]),
                ("Administration Staff", []),
            ]),
            ("Other Departments", [("Department Heads and Staff", [])]),
        ])]),
    "bq_tna": ("flow", [[
        "Organizational and job analysis",
        "Identify skill gaps",
        "Set training objectives",
        "Design content and schedule",
        "Deliver training session",
        "Collect participant feedback",
        "Evaluate learning and behaviour",
        "Report results to management",
    ]], {"per_row": 4}),
    "bq_appraisal": ("cycle", [[
        "Set goals and standards",
        "Monitor performance",
        "Collect appraisal forms",
        "Appraisal discussion",
        "Feedback and development plan",
        "Reward and recognition decisions",
    ], "Performance\nAppraisal Cycle"]),
    "bq_survey": ("flow", [[
        "Design questionnaire",
        "Pilot with a small group",
        "Distribute to employees",
        "Collect responses",
        "Analyse results",
        "Present findings",
    ]], {"per_row": 3}),
    "bq_gantt": ("gantt", [[
        ("Orientation and HR procedures", 1, 1),
        ("Training needs assessment", 2, 3),
        ("Training session support", 3, 5),
        ("Performance appraisal records", 4, 6),
        ("Employee engagement survey", 6, 7),
        ("Final report and handover", 8, 8),
        ("Training records and filing", 1, 8),
    ], 8, ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6', 'Week 7', 'Week 8']]),
    "dt_org": ("tree", [(
        "Head of Organization", [
            ("Head of Human Resources", [
                ("HR Officers", [("Intern (HR Operations)", [])]),
                ("Administration Staff", []),
            ]),
            ("Other Departments", [("Department Heads and Staff", [])]),
        ])]),
    "dt_payroll": ("flow", [[
        "Daily attendance recorded",
        "Leave applications approved",
        "Monthly attendance reconciled",
        "Overtime and deductions checked",
        "Payroll input sheet prepared",
        "Reviewed by HR Officer",
        "Salary processed by finance",
        "Records filed and queries answered",
    ]], {"per_row": 4}),
    "dt_hris": ("hub", ["Employee\nMaster Record", [
        "Personal and contact details",
        "Appointment and contract",
        "Attendance and leave",
        "Salary and benefits",
        "Training and appraisal",
        "Exit and clearance",
    ]], {"bw": 560, "bh": 200}),
    "dt_gantt": ("gantt", [[
        ("Orientation and HR procedures", 1, 1),
        ("Attendance and leave records", 2, 4),
        ("Payroll input support", 3, 5),
        ("Benefits and compliance documents", 5, 6),
        ("Digital employee database", 6, 7),
        ("Final report and handover", 8, 8),
        ("Employee queries and filing", 1, 8),
    ], 8, ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6', 'Week 7', 'Week 8']]),
}
