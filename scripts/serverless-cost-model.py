#!/usr/bin/env python3
"""Gross planning estimates, not measurements, quotes, budget caps or spending approval."""
from decimal import Decimal as D
import argparse,json

def estimate(bookings,retained_cloud_sql=True,email=0):
    if not isinstance(bookings,int) or bookings<0 or bookings>100000 or email<0:raise ValueError('Invalid planning input')
    n=D(bookings)
    active=D("12.5")+n/D(3)
    lines={
        'cloudflare':D(5)+max(D(0),n*300-D(10000000))/D(1000000)*D('.30')+max(D(0),n*4500-D(30000000))/D(1000000)*D('.02'),
        'neon_compute':active*D('.5')*D('.106'),
        'neon_storage_history':(D(5)+n/D(10000))*D('.35')+D('.20'),
        'run_compute':(D(1200)+n*70)*D('.000024')+(D(1200)+n*70)*2*D('.0000025'),
        'run_requests':(D(720)+n*120)/D(1000000)*D('.40'),
        'network_reserve':n*D('.012')*D('.25'),
        'queue':max(D(0),n*50-D(1000000))/D(1000000)*D('.40'),
        'scheduler':D('.50'), 'secrets_registry':D('.41'),
        'offsite':(D(55)+n/D(1000))*D('.00695'),
        'logs_reserve':n*D('.005')*D('.50'), 'email_input':D(str(email)),
        'retained_cloud_sql_psc_dns':D('58.51') if retained_cloud_sql else D(0),
    }
    return {'status':'UNMEASURED_PLANNING_ONLY','bookings':bookings,'databaseActiveHoursAssumed':float(active),
            'retainedCloudSqlIncluded':retained_cloud_sql,'linesUSD':{k:float(v.quantize(D('.0001'))) for k,v in lines.items()},
            'grossBeforeTaxUSD':float(sum(lines.values()).quantize(D('.01'))),
            'exclusions':['Actual applicable taxes','Measured cold starts and active time','Provider overages beyond assumptions','Email provider quotation'],
            'controls':'Alerts are not hard caps. No free credit assumed for Run. Retained infrastructure requires separate retirement authority.'}
def estimate_native(bookings,retained_cloud_sql=True,email=5):
    """Owner-selected native architecture; assumptions explicitly exclude provider acceptance."""
    if not isinstance(bookings,int) or isinstance(bookings,bool) or bookings<0 or bookings>100000 or email<0:
        raise ValueError('Invalid planning input')
    n=D(bookings)
    lines={
        'cloudflare':D(0),
        'frontend_run':n*D(500)*(D('.2')*(D('.000024')+D('.5')*D('.0000025'))+D('.4')/D(1000000)),
        'backend_run':n*D(100)*(D('.5')*(D('.000024')+D(2)*D('.0000025'))+D('.4')/D(1000000)),
        'network_logs_reserve':n*D('.0055'),
        'neon_free_within_quota':D(0), 'scheduler_tasks_reserve':D('.50'),
        'secrets_registry':D('.41'), 'backup_restore_reserve':D('1.38'),
        'email_input':D(str(email)),
        'retained_cloud_sql_psc_dns':D('58.51') if retained_cloud_sql else D(0),
    }
    return {'status':'UNMEASURED_PLANNING_ONLY','architecture':'CLOUD_RUN_FRONTEND_BACKEND_NEON',
            'bookings':bookings,'retainedCloudSqlIncluded':retained_cloud_sql,
            'linesUSD':{k:float(v.quantize(D('.0001'))) for k,v in lines.items()},
            'grossBeforeTaxUSD':float(sum(lines.values()).quantize(D('.01'))),
            'assumptions':{'frontendRequestsPerBooking':500,'frontendSecondsPerRequest':0.2,'frontendCpu':1,'frontendGiB':0.5,
                           'backendRequestsPerBooking':100,'backendSecondsPerRequest':0.5,'backendCpu':1,'backendGiB':2,
                           'neon':'Free quotas and autosuspend must actually qualify; zero is not a measured bill'},
            'exclusions':['Startup/shutdown and probe CPU','Actual DNS hosting/domain renewal','Supported custom-domain routing',
                          'Applicable taxes','Unquoted email/backup overages','Measured retry, database active time and traffic'],
            'controls':'No free credits assumed; min0 is not zero total cost. Alerts are not hard caps. Retained Cloud SQL requires approved cutover before retirement.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bookings',type=int,default=0);p.add_argument('--email',type=float,default=5)
    p.add_argument('--architecture',choices=['native','historical-cloudflare'],default='native')
    a=p.parse_args();model=estimate_native if a.architecture=='native' else estimate
    print(json.dumps(model(a.bookings,email=a.email),indent=2))
