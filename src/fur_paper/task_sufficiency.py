"""Task-level research tolerances; not industry acceptance criteria."""
TOLERANCES={'building_annual_relative_error':.05,'zone_annual_nmae':.10,'building_sensitivity':[.01,.02,.05,.10],'zone_sensitivity':[.05,.10,.20,.30],'design_ranking_tie_relative':1e-6}

def assess(comparison):
    b=comparison['building_and_zone'];out={}
    for channel,r in b.items():
        be=r.get('building_relative_error');ze=r.get('crosswalk_annual_zone_nmae')
        out[channel]={'building_sufficient':be<=.05 if be is not None else None,'zone_sufficient':ze<=.1 if ze is not None else None,'building_sensitivity':{str(t):be<=t if be is not None else None for t in TOLERANCES['building_sensitivity']},'zone_sensitivity':{str(t):ze<=t if ze is not None else None for t in TOLERANCES['zone_sensitivity']},'hourly_zone_rmse_kwh':r.get('crosswalk_hourly_zone_rmse_kwh'),'peak_zone_mae_kw':r.get('crosswalk_peak_zone_mae_kw')}
    return out

def rank(a,b,scale):
    if abs(a-b)<=TOLERANCES['design_ranking_tie_relative']*max(abs(scale),1.):return 'tie'
    return 'A' if a<b else 'B'
