# questionnaire.py

class Question:
    def __init__(self, text, options, follow_up=None):
        self.text = text
        self.options = options
        self.follow_up = follow_up

def get_questionnaire_structure():
    return {
        "start": Question("What problem are you facing? Please select one of the options below:", [
            ("Protections against unfair treatment, discrimination, bullying, and fundamental human rights.", "protections"),
            ("Issues related to marriage, divorce, child custody, and adoption.", "marriage"),
            ("Unlawful acts that can cause harm to people or animals, including violence, theft, accidents, and the treatment of animals.", "unlawful"),
            ("Agreements made between individuals or businesses, covering responsibilities and protections against unfair practices.", "agreements"),
            ("Workplace issues related to hiring, job termination, discrimination, and workers' rights.", "workplace"),
            ("Ownership, use, and transfer of property, including real estate transactions and leasing agreements.", "property"),
            ("Rights over creations of the mind, such as inventions, artistic works, and laws related to the internet and digital information.", "ip"),
            ("Legal rules governing financial transactions, debt management, bankruptcy, and tax obligations.", "finance"),
            ("Regulations designed to protect the environment, public health, pollution, and access to healthcare services.", "environment"),
            ("Laws governing interactions between countries, issues related to migration, citizenship status, and individual rights in different jurisdictions.", "immigration"),
        ]),
        
        "protections": Question("Which best describes your concern?", [
            ("Discrimination", "discrimination"),
            ("Bullying", "bullying"),
            ("Human rights violation", "human_rights"),
        ]),
        
        "discrimination": Question("Is it based on:", [
            ("Race", "race"),
            ("Gender", "gender"),
            ("Age", "age"),
            ("Disability", "disability"),
        ]),
        
        "bullying": Question("Is it:", [
            ("Workplace bullying", "workplace_bullying"),
            ("School bullying", "school_bullying"),
            ("Online bullying", "online_bullying"),
        ]),
        
        "human_rights": Question("Does it involve:", [
            ("Police misconduct", "police_misconduct"),
            ("Freedom of speech", "freedom_of_speech"),
            ("Other civil rights issues", "other_civil_rights"),
        ]),

        "marriage": Question("Which best describes your concern?", [
            ("Divorce or separation", "divorce"),
            ("Child custody or support", "custody"),
            ("Adoption", "adoption"),
        ]),
        
        "divorce": Question("Are you looking for:", [
            ("Legal representation", "divorce_representation"),
            ("Mediation services", "divorce_mediation"),
            ("Property division advice", "property_division"),
        ]),
        
        "custody": Question("Are you dealing with:", [
            ("Parenting plans", "parenting_plans"),
            ("Modification of support", "modification_support"),
            ("Enforcement of court orders", "enforcement_orders"),
        ]),
        
        "adoption": Question("Which type of adoption are you interested in?", [
            ("Domestic adoption", "domestic_adoption"),
            ("International adoption", "international_adoption"),
            ("Stepparent adoption", "stepparent_adoption"),
        ]),

        "unlawful": Question("Which type of unlawful act are you dealing with?", [
            ("Violence or assault", "violence"),
            ("Theft or burglary", "theft"),
            ("Animal cruelty", "animal_cruelty"),
        ]),
        
        "violence": Question("Are you a:", [
            ("Victim", "victim"),
            ("Witness", "witness"),
        ]),
        
        "theft": Question("Did you experience:", [
            ("Personal property theft", "personal_theft"),
            ("Business-related theft", "business_theft"),
        ]),
        
        "animal_cruelty": Question("Is this issue related to:", [
            ("Reporting abuse", "report_abuse"),
            ("Seeking legal action against an individual or organization", "legal_action"),
        ]),

        "agreements": Question("Which type of agreement do you have?", [
            ("Employment contract", "employment_contract"),
            ("Rental or lease agreement", "rental_agreement"),
            ("Business contract", "business_contract"),
        ]),
        
        "employment_contract": Question("Are you facing issues related to:", [
            ("Terms of employment", "terms_employment"),
            ("Termination", "termination"),
        ]),
        
        "rental_agreement": Question("Is your concern about:", [
            ("Payment issues", "payment_issues"),
            ("Lease violations", "lease_violations"),
        ]),
        
        "business_contract": Question("Is the dispute related to:", [
            ("Breach of contract", "breach_contract"),
            ("Negotiation issues", "negotiation_issues"),
        ]),

        "workplace": Question("Which workplace issue are you encountering?", [
            ("Hiring practices", "hiring_practices"),
            ("Termination of employment", "termination_employment"),
            ("Workplace harassment", "workplace_harassment"),
        ]),
        
        "hiring_practices": Question("Do you believe there was:", [
            ("Discrimination in hiring", "discrimination_hiring"),
            ("Unfair dismissal", "unfair_dismissal"),
        ]),
        
        "termination_employment": Question("Are you contesting:", [
            ("Wrongful termination", "wrongful_termination"),
            ("Layoff issues", "layoff_issues"),
        ]),
        
        "workplace_harassment": Question("Is it related to:", [
            ("Sexual harassment", "sexual_harassment"),
            ("Discriminatory treatment", "discriminatory_treatment"),
        ]),

        "property": Question("Which property issue applies to you?", [
            ("Buying or selling real estate", "buy_sell"),
            ("Rental disputes", "rental_disputes"),
            ("Property management", "property_management"),
        ]),
        
        "buy_sell": Question("Are you facing issues related to:", [
            ("Contract disputes", "contract_disputes"),
            ("Title issues", "title_issues"),
        ]),
        
        "rental_disputes": Question("Is the issue about:", [
            ("Tenant rights", "tenant_rights"),
            ("Landlord obligations", "landlord_obligations"),
        ]),
        
        "property_management": Question("Are you seeking help regarding:", [
            ("Lease agreements", "lease_agreements"),
            ("Evictions", "evictions"),
        ]),

        "ip": Question("Which intellectual property issue are you facing?", [
            ("Copyright violation", "copyright_violation"),
            ("Trademark issues", "trademark_issues"),
            ("Patent disputes", "patent_disputes"),
        ]),
        
        "copyright_violation": Question("Is it related to:", [
            ("Artistic work", "artistic_work"),
            ("Music or film", "music_film"),
        ]),
        
        "trademark_issues": Question("Are you concerned about:", [
            ("Trademark registration", "trademark_registration"),
            ("Infringement claims", "infringement_claims"),
        ]),
        
        "patent_disputes": Question("Is the issue regarding:", [
            ("Patent registration", "patent_registration"),
            ("Invalidation of a patent", "invalidation_patent"),
        ]),

        "finance": Question("Which financial issue are you dealing with?", [
            ("Debt management", "debt_management"),
            ("Bankruptcy", "bankruptcy"),
            ("Tax obligations", "tax_obligations"),
        ]),
        
        "debt_management": Question("Are you facing:", [
            ("Credit card debt", "credit_card_debt"),
            ("Personal loans", "personal_loans"),
        ]),
        
        "bankruptcy": Question("Are you considering:", [
            ("Chapter 7 bankruptcy", "chapter7"),
            ("Chapter 13 bankruptcy", "chapter13"),
        ]),
        
        "tax_obligations": Question("Is your concern about:", [
            ("Personal taxes", "personal_taxes"),
            ("Business taxes", "business_taxes"),
        ]),

        "environment": Question("Which environmental issue do you need assistance with?", [
            ("Pollution", "pollution"),
            ("Access to healthcare services", "access_healthcare"),
            ("Land use regulation", "land_use_regulation"),
        ]),
        
        "pollution": Question("Is it:", [
            ("Air pollution", "air_pollution"),
            ("Water pollution", "water_pollution"),
        ]),
        
        "access_healthcare": Question("Are you concerned about:", [
            ("Environmental health impacts", "health_impacts"),
            ("Discriminatory healthcare practices", "discriminatory_healthcare"),
        ]),
        
        "land_use_regulation": Question("Is it related to:", [
            ("Zoning laws", "zoning_laws"),
            ("Development approvals", "development_approvals"),
        ]),

        "immigration": Question("Which immigration issue are you facing?", [
            ("Visa applications", "visa_applications"),
            ("Citizenship", "citizenship"),
            ("Deportation issues", "deportation_issues"),
        ]),
        
        "visa_applications": Question("Are you dealing with:", [
            ("Work visa", "work_visa"),
            ("Student visa", "student_visa"),
        ]),
        
        "citizenship": Question("Do you need assistance with:", [
            ("Naturalization process", "naturalization"),
            ("Dual citizenship", "dual_citizenship"),
        ]),
        
        "deportation_issues": Question("Are you facing:", [
            ("Legal representation", "legal_representation"),
            ("Appeals processes", "appeals_processes"),
        ]),
    }