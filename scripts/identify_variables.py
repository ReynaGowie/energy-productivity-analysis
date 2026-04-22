"""
Identify key variables in ATUS dataset for research-grade analysis.
This script reads the raw ATUS data and identifies candidate variables for:
- Survey weights
- Day of week/weekday-weekend
- Demographics (age, sex)
- Employment status and labor force indicators
- Sleep and work timing variables
"""

import pandas as pd
import os

# Read the raw ATUS data
data_path = 'data/raw/atussum-0324/atussum_0324.dat'
df = pd.read_csv(data_path, nrows=100)  # Read sample to identify variables

# Define candidate variables by category
candidate_variables = {
    'survey_weights': [
        {
            'variable': 'TUFNWGTP',
            'description': 'ATUS final weight - Primary survey weight for population estimates',
            'type': 'weight',
            'notes': 'Use for weighted descriptive statistics'
        },
        {
            'variable': 'TU20FWGT',
            'description': 'ATUS final weight with method used for 2020 pandemic - Alternative weight for pandemic period',
            'type': 'weight',
            'notes': 'Use for 2020+ analyses if pandemic methodology is relevant'
        }
    ],
    
    'day_of_week': [
        {
            'variable': 'TUDIARYDAY',
            'description': 'Day of the week of diary day (1=Sunday, 2=Monday, ..., 7=Saturday)',
            'type': 'categorical',
            'notes': 'Can be used to create weekday/weekend indicator'
        },
        {
            'variable': 'TRHOLIDAY',
            'description': 'Flag to indicate if diary day was a holiday',
            'type': 'binary',
            'notes': 'Important for distinguishing regular vs holiday patterns'
        }
    ],
    
    'demographics_age': [
        {
            'variable': 'TEAGE',
            'description': 'Edited: age of respondent',
            'type': 'continuous',
            'notes': 'Can be categorized into age groups (e.g., 18-24, 25-34, 35-44, 45-54, 55-64, 65+)'
        }
    ],
    
    'demographics_sex': [
        {
            'variable': 'TESEX',
            'description': 'Edited: sex of respondent (1=Male, 2=Female)',
            'type': 'categorical',
            'notes': 'Binary indicator for sex-based comparisons'
        }
    ],
    
    'employment_status': [
        {
            'variable': 'TELFS',
            'description': 'Edited: labor force status (1=Employed, 2=Unemployed, 3=Not in labor force)',
            'type': 'categorical',
            'notes': 'Primary employment status indicator'
        },
        {
            'variable': 'TESPEMPNOT',
            'description': 'Edited: employment status of spouse or unmarried partner',
            'type': 'categorical',
            'notes': 'Useful for household-level analysis'
        }
    ],
    
    'labor_force_indicators': [
        {
            'variable': 'TRDPFTPT',
            'description': 'Full time or part time employment status of respondent (1=Full-time, 2=Part-time, -1=Not applicable)',
            'type': 'categorical',
            'notes': 'Distinguishes full-time vs part-time workers'
        },
        {
            'variable': 'TRSPFTPT',
            'description': 'Full time or part time employment status of spouse or unmarried partner',
            'type': 'categorical',
            'notes': 'Spouse/partner employment intensity'
        },
        {
            'variable': 'TEMJOT',
            'description': 'Edited: in the last seven days did you have more than one job? (1=Yes, 2=No)',
            'type': 'binary',
            'notes': 'Multiple job holder indicator'
        },
        {
            'variable': 'TEHRUSLT',
            'description': 'Edited: total hours usually worked per week (sum of TEHRUSL1 and TEHRUSL2)',
            'type': 'continuous',
            'notes': 'Usual weekly work hours for employed respondents'
        }
    ],
    
    'sleep_timing': [
        {
            'variable': 't010101',
            'description': 'Sleeping - total minutes spent sleeping',
            'type': 'continuous (minutes)',
            'notes': 'Primary sleep variable. Can convert to hours (divide by 60)'
        },
        {
            'variable': 't010102',
            'description': 'Sleeplessness - minutes spent unable to sleep',
            'type': 'continuous (minutes)',
            'notes': 'May indicate sleep quality issues'
        },
        {
            'variable': 't010199',
            'description': 'Sleeping, n.e.c. (not elsewhere classified) - other sleep-related activities',
            'type': 'continuous (minutes)',
            'notes': 'Minor sleep-related activities'
        }
    ],
    
    'work_timing': [
        {
            'variable': 't050101',
            'description': 'Work, main job - minutes spent working at main job',
            'type': 'continuous (minutes)',
            'notes': 'Primary work variable. Can convert to hours (divide by 60)'
        },
        {
            'variable': 't050102',
            'description': 'Work, other job(s) - minutes spent working at other jobs',
            'type': 'continuous (minutes)',
            'notes': 'Secondary job work time. Add to t050101 for total work time'
        },
        {
            'variable': 't050103',
            'description': 'Security procedures related to work - minutes on work-related security',
            'type': 'continuous (minutes)',
            'notes': 'Work-related but not productive work time'
        },
        {
            'variable': 't050189',
            'description': 'Working, n.e.c. - other work-related activities',
            'type': 'continuous (minutes)',
            'notes': 'Miscellaneous work activities'
        },
        {
            'variable': 't180501',
            'description': 'Travel related to working - minutes spent commuting to/from work',
            'type': 'continuous (minutes)',
            'notes': 'Commute time. Important for total work-related time'
        },
        {
            'variable': 't180502',
            'description': 'Travel related to work-related activities - minutes traveling for work-related business',
            'type': 'continuous (minutes)',
            'notes': 'Business travel time'
        }
    ],
    
    'additional_demographics': [
        {
            'variable': 'PEEDUCA',
            'description': 'Edited: highest level of school completed or highest degree received',
            'type': 'categorical',
            'notes': 'Education level - useful control variable'
        },
        {
            'variable': 'PTDTRACE',
            'description': 'Race (topcoded)',
            'type': 'categorical',
            'notes': 'Race/ethnicity - useful control variable'
        },
        {
            'variable': 'PEHSPNON',
            'description': 'Edited: are you Spanish, Hispanic, or Latino?',
            'type': 'categorical',
            'notes': 'Hispanic origin - useful control variable'
        },
        {
            'variable': 'TRCHILDNUM',
            'description': 'Number of household children under 18',
            'type': 'continuous',
            'notes': 'Household composition - may affect sleep/work patterns'
        },
        {
            'variable': 'TRYHHCHILD',
            'description': 'Age of youngest household child under 18',
            'type': 'continuous',
            'notes': 'Presence of young children may affect sleep/work patterns'
        },
        {
            'variable': 'TUYEAR',
            'description': 'Year of diary day',
            'type': 'categorical',
            'notes': 'Year indicator - useful for time trends or period effects'
        }
    ]
}

# Convert to DataFrame and save
all_variables = []
for category, vars_list in candidate_variables.items():
    for var_info in vars_list:
        var_info['category'] = category
        all_variables.append(var_info)

vars_df = pd.DataFrame(all_variables)

# Reorder columns
vars_df = vars_df[['category', 'variable', 'description', 'type', 'notes']]

# Save to outputs/tables/
output_dir = 'outputs/tables'
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'candidate_variables.csv')
vars_df.to_csv(output_path, index=False)

print(f"Candidate variables saved to: {output_path}")
print(f"\nTotal variables identified: {len(vars_df)}")
print(f"\nVariables by category:")
print(vars_df.groupby('category').size())

# Print summary for user
print("\n" + "="*80)
print("CANDIDATE VARIABLES SUMMARY")
print("="*80)

for category, vars_list in candidate_variables.items():
    print(f"\n{category.upper().replace('_', ' ')}:")
    print("-" * 80)
    for var in vars_list:
        print(f"  - {var['variable']}: {var['description']}")
        if var.get('notes'):
            print(f"    Note: {var['notes']}")
