
class LeadSegmenter:
    """Segment leads by tier and region"""
    
    def __init__(self, config):
        self.config = config
        self.tiers = config['processing']['tiers']
    
    def segment(self, leads):
        """Segment leads and add tier/region info"""
        segmented_leads = []
        
        for lead in leads:
            # Classify by tier
            lead['tier'] = self.classify_tier(lead)
            
            # Add region
            lead['region'] = self.get_region(lead)
            
            segmented_leads.append(lead)
        
        return segmented_leads
    
    def classify_tier(self, lead):
        """Classify lead into tier based on company size"""
        size = lead.get('company_size', '')
        
        # Try to extract numeric value
        try:
            if isinstance(size, str):
                # Extract first number from string
                import re
                numbers = re.findall(r'\d+', size)
                if numbers:
                    units = int(numbers[0])
                else:
                    return 'tier3'  # Default
            else:
                units = int(size)
            
            if units >= self.tiers['tier1']:
                return 'tier1'
            elif units >= self.tiers['tier2']:
                return 'tier2'
            else:
                return 'tier3'
                
        except (ValueError, TypeError):
            return 'tier3'  # Default to lowest tier
    
    def get_region(self, lead):
        """Get region from state"""
        state = lead.get('state', '').upper()
        
        # Simple region mapping
        regions = {
            'IL': 'Midwest',
            'TX': 'South',
            'FL': 'South',
            'CA': 'West',
            'NY': 'Northeast'
        }
        
        return regions.get(state, 'Other')