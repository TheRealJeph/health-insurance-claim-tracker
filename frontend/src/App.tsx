import {useEffect,useState,FormEvent} from 'react';
import {Routes,Route,Link,Navigate,useNavigate,useParams,NavLink} from 'react-router-dom';import {ShieldCheck,LayoutDashboard,ClipboardList,Plus,Bell,UserRound,BarChart3,Sun,Moon,LogOut,Search,FileText,Clock3,CheckCircle2,XCircle,Upload,Eye,Languages, PanelLeftOpen, PanelLeftClose} from 'lucide-react';import api from './api';
type U={id:number;email:string;first_name:string;last_name:string;role:string;phone:string;facility?:number|null;officer_approval_status?:string};type C={id:number;reference:string;patient_name:string;facility_name:string;facility:number;amount:string;description:string;status:string;rejection_reason:string;submitted_at:string;documents:any[];history:any[]};
export default function App(){const [user,Ux]=useState<U|null>(null),[ready,R]=useState(false),[dark,D]=useState(false);useEffect(()=>{if(localStorage.getItem('hitc_token'))api.get('/auth/me/').then(x=>Ux(x.data)).catch(()=>localStorage.removeItem('hitc_token')).finally(()=>R(true));else R(true)},[]);useEffect(()=>{document.documentElement.dataset.theme=dark?'dark':'light'},[dark]);const login=async(e:string,p:string)=>{const {data}=await api.post('/auth/login/',{email:e,password:p});localStorage.setItem('hitc_token',data.token);Ux((await api.get('/auth/me/')).data)};if(!ready)return <p>Loading…</p>;return <Routes><Route path="/login" element={<Login login={login}/>}/><Route path="/register" element={<Register done={Ux}/>}/><Route path="/registration-pending" element={<RegistrationPending/>}/><Route path="*" element={user?<Shell user={user} logout={()=>{localStorage.removeItem('hitc_token');Ux(null)}} dark={dark} toggle={()=>D(!dark)}/>:<Navigate to="/login"/>}/></Routes>}
function Login({login}:{login:(e:string,p:string)=>Promise<void>}){const [email,E]=useState(''),[password,P]=useState(''),[error,X]=useState('');const nav=useNavigate();return <div className="auth"><div className="hero"><div className="auth-brand">
  <img src="/images/logo.png" alt="Health Insurance Claim Tracker logo" />
</div><div><h1>Your health,<br/><em>our priority.</em></h1><p>Track and manage your insurance claims with clarity and confidence.</p></div></div><form className="authcard" onSubmit={async(e:FormEvent)=>{e.preventDefault();try{await login(email,password);nav('/')}catch(error:any){X(error?.response?.data?.detail||'Sign in failed. Check your details.')}}}><small>SECURE ACCOUNT ACCESS</small><h2>Welcome back</h2><p>Sign in to access your account.</p><label>Email<input type="email" required value={email} onChange={e=>E(e.target.value)}/></label><label>Password<input type="password" required value={password} onChange={e=>P(e.target.value)}/></label>{error&&<p className="error">{error}</p>}<button className="primary">Sign in</button><p>Don't have an account? <Link to="/register">Create account</Link></p><Link to="/forgot-password">Forgot password?</Link></form></div>}
function Register({done}:{done:(u:U)=>void}){
 const [f,F]=useState<any>({email:'',first_name:'',last_name:'',phone:'',password:'',role:'patient',facility:''});
 const [facilities,SetFacilities]=useState<any[]>([]);
 const [err,E]=useState('');
 const nav=useNavigate();
 useEffect(()=>{api.get('/facilities/').then(r=>SetFacilities(r.data)).catch(()=>E('Could not load healthcare facilities.'))},[]);
 return <div className="auth">
  <div className="hero"><div className="auth-brand">
  <img src="/images/logo.png" alt="Health Insurance Claim Tracker logo" />
</div><h1>Care, clarity<br/><em>and confidence.</em></h1></div>
  <form className="authcard" onSubmit={async(e:FormEvent)=>{
   e.preventDefault();
   try{
    const payload={...f,facility:f.role==='officer'?Number(f.facility):null};
    const {data}=await api.post('/auth/register/',payload);
    if(f.role==='officer'){
     nav('/registration-pending');
     return;
    }
    localStorage.setItem('hitc_token',data.token);
    done(data.user);
    nav('/patient/dashboard');
   }catch(error:any){
    const detail=error?.response?.data?.detail;
    const fields=error?.response?.data;
    E(detail|| (fields?Object.values(fields).flat().join(' '):'Registration failed. Please check your information.'));
   }
  }}>
   <h2>Create account</h2>
   <p>Choose the type of account you want to create.</p>
   <label>Account type
    <select value={f.role} onChange={e=>F({...f,role:e.target.value,facility:''})}>
     <option value="patient">Patient</option>
     <option value="officer">Insurance Officer</option>
    </select>
   </label>
   <label>First name<input required value={f.first_name} onChange={e=>F({...f,first_name:e.target.value})}/></label>
   <label>Last name<input required value={f.last_name} onChange={e=>F({...f,last_name:e.target.value})}/></label>
   <label>Email<input type="email" required value={f.email} onChange={e=>F({...f,email:e.target.value})}/></label>
   <label>Phone number<input value={f.phone} onChange={e=>F({...f,phone:e.target.value})}/></label>
   {f.role==='officer'&&<label>Healthcare facility
    <select required value={f.facility} onChange={e=>F({...f,facility:e.target.value})}>
     <option value="">Select your facility</option>
     {facilities.map(x=><option key={x.id} value={x.id}>{x.name}{x.district?` — ${x.district}`:''}</option>)}
    </select>
   </label>}
   <label>Password (minimum 8 characters)<input type="password" minLength={8} required value={f.password} onChange={e=>F({...f,password:e.target.value})}/></label>
   {err&&<p className="error">{err}</p>}
   <button className="primary">Create account</button>
   <p>Already registered? <Link to="/login">Sign in</Link></p>
  </form>
 </div>
}
function RegistrationPending(){
 return <div className="auth">
  <div className="hero"><div className="auth-brand">
  <img src="/images/logo.png" alt="Health Insurance Claim Tracker logo" />
</div><h1>Registration<br/><em>received.</em></h1></div>
  <div className="authcard">
   <h2>Awaiting administrator approval</h2>
   <p>Your insurance officer registration has been submitted. You will be able to sign in after an administrator reviews and approves your account.</p>
   <Link className="primary" to="/login">Return to sign in</Link>
  </div>
 </div>
}
function Shell({
  user,
  logout,
  dark,
  toggle,
}: {
  user: U;
  logout: () => void;
  dark: boolean;
  toggle: () => void;
}) {
  const [collapsed, setCollapsed] = useState(false);

  const admin = user.role === 'admin';
  const off = user.role === 'officer';

  const links: any[] = admin
    ? [
        ['/admin/dashboard', 'Dashboard', LayoutDashboard],
        ['/admin/claims', 'All Claims', ClipboardList],
        ['/admin/officers', 'Officer approvals', UserRound],
      ]
    : off
    ? [
        ['/officer/dashboard', 'Dashboard', LayoutDashboard],
        ['/officer/claims', 'All Claims', ClipboardList],
        ['/officer/analytics', 'Claims Analytics', BarChart3],
        ['/officer/profile', 'Officer Profile', UserRound],
      ]
    : [
        ['/patient/dashboard', 'Dashboard', LayoutDashboard],
        ['/patient/claims', 'My Claims', ClipboardList],
        ['/patient/claims/new', 'Submit New Claim', Plus],
        ['/patient/notifications', 'Notifications', Bell],
        ['/patient/profile', 'My Profile', UserRound],
      ];

  const dashboard = admin
    ? '/admin/dashboard'
    : off
    ? '/officer/dashboard'
    : '/patient/dashboard';

  const profilePath = admin
    ? dashboard
    : off
    ? '/officer/profile'
    : '/patient/profile';

  const firstInitial = user.first_name?.trim().charAt(0) || '';
  const lastInitial = user.last_name?.trim().charAt(0) || '';
  const initials = (firstInitial + lastInitial).toUpperCase()
    || user.email.charAt(0).toUpperCase();

  return (
    <div className={collapsed ? 'shell is-collapsed' : 'shell'}>
      <aside>
        <div className="sidebar-top">
          <Link
            className="brand"
            to={dashboard}
            title="Return to dashboard"
          >
            <img
              src="/images/logo.png"
              alt="Health Insurance Claim Tracker logo"
            />
          </Link>

          <button
            type="button"
            className="sidebar-toggle"
            onClick={() => setCollapsed(!collapsed)}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed
              ? <PanelLeftOpen size={19} />
              : <PanelLeftClose size={19} />}
          </button>
        </div>

        <small className="workspace-label">WORKSPACE</small>

        {links.map(([to, name, Icon]: any) => (
          <NavLink
            className={({ isActive }) =>
              isActive ? 'nav active' : 'nav'
            }
            to={to}
            key={to}
            title={collapsed ? name : undefined}
          >
            <Icon size={19} />
            <span>{name}</span>
          </NavLink>
        ))}

        <div className="bottom">
          <button
            type="button"
            className="nav"
            onClick={toggle}
            title={collapsed ? 'Change theme' : undefined}
          >
            {dark ? <Sun size={19} /> : <Moon size={19} />}
            <span>Theme</span>
          </button>

          <button
            type="button"
            className="nav"
            title={collapsed ? 'Change language' : undefined}
          >
            <Languages size={19} />
            <span>English / Kinyarwanda</span>
          </button>

          <button
            type="button"
            className="nav"
            onClick={logout}
            title={collapsed ? 'Sign out' : undefined}
          >
            <LogOut size={19} />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      <main>
        <header>
          <div>
            <small>HEALTH INSURANCE SERVICES</small>
            <h2>
              {admin
                ? 'Administrator workspace'
                : off
                ? 'Officer workspace'
                : 'Patient portal'}
            </h2>
          </div>

          <Link
            to={profilePath}
            className="header-profile"
            title="Open profile"
          >
            <div className="profile-avatar">
              {initials}
            </div>

            <span>
              {user.first_name} {user.last_name}
            </span>
          </Link>
        </header>

        <div className="content">
          <Routes>
            <Route index element={<Navigate to={dashboard} />} />

            <Route
              path="admin/dashboard"
              element={<AdminDashboard />}
            />
            <Route
              path="admin/claims"
              element={<Claims officer admin />}
            />
            <Route
              path="admin/claims/:id"
              element={<Detail officer={false} admin />}
            />
            <Route
              path="admin/officers"
              element={<AdminDashboard />}
            />

            <Route
              path="patient/dashboard"
              element={<Dashboard officer={false} />}
            />
            <Route
              path="officer/dashboard"
              element={<Dashboard officer />}
            />

            <Route
              path="patient/claims"
              element={<Claims officer={false} />}
            />
            <Route
              path="officer/claims"
              element={<Claims officer />}
            />

            <Route
              path="patient/claims/new"
              element={<NewClaim />}
            />

            <Route
              path="patient/claims/:id"
              element={<Detail officer={false} />}
            />
            <Route
              path="officer/claims/:id/review"
              element={<Detail officer />}
            />

            <Route
              path="patient/notifications"
              element={<Notifications />}
            />
            <Route
              path="patient/profile"
              element={<Profile user={user} />}
            />
            <Route
              path="officer/profile"
              element={<Profile user={user} />}
            />
            <Route
              path="officer/analytics"
              element={<Dashboard officer />}
            />

            <Route
              path="*"
              element={<Navigate to={dashboard} />}
            />
          </Routes>
        </div>
      </main>
    </div>
  );
}
function Title({title,sub,action}:{title:string;sub:string;action?:any}){return <div className="title"><div><small>CLAIM MANAGEMENT</small><h1>{title}</h1><p>{sub}</p></div>{action}</div>}
function Badge({s}:{s:string}){return <span className={'badge '+s}>{s.replace('_',' ')}</span>}
function useClaims(){const [items,I]=useState<C[]>([]),[error,E]=useState('');useEffect(()=>{api.get('/claims/').then(r=>I(r.data)).catch(()=>E('Could not load claims. Ensure the backend is running.'))},[]);return {items,error}}
function Table({
  items,
  officer,
  admin = false,
}: {
  items: C[];
  officer: boolean;
  admin?: boolean;
}) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            <th>Reference</th>
            {(officer || admin) && <th>Patient</th>}
            <th>Facility</th>
            <th>Amount</th>
            <th>Status</th>
            <th>Date</th>
            <th></th>
          </tr>
        </thead>

        <tbody>
          {items.map(c => (
            <tr key={c.id}>
              <td><b>{c.reference}</b></td>

              {(officer || admin) && (
                <td>{c.patient_name}</td>
              )}

              <td>{c.facility_name}</td>

              <td>
                RWF {Number(c.amount).toLocaleString()}
              </td>

              <td><Badge s={c.status} /></td>

              <td>
                {new Date(c.submitted_at).toLocaleDateString()}
              </td>

              <td>
                <Link
                  to={
                    admin
                      ? `/admin/claims/${c.id}`
                      : officer
                      ? `/officer/claims/${c.id}/review`
                      : `/patient/claims/${c.id}`
                  }
                >
                  <Eye size={16} />
                </Link>
              </td>
            </tr>
          ))}

          {!items.length && (
            <tr>
              <td colSpan={7} className="empty">
                No claims yet.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}function Dashboard({officer}:{officer:boolean}){const {items,error}=useClaims(),[stats,S]=useState<any>({});useEffect(()=>{api.get('/analytics/overview/').then(r=>S(r.data)).catch(()=>{})},[]);return <><Title title={officer?'Officer dashboard':'Patient dashboard'} sub="Here is your claims overview." action={!officer?<Link className="primary" to="/patient/claims/new"><Plus size={16}/> Submit a claim</Link>:null}/><div className="stats">{[['Total claims',stats.total_claims||0,FileText],['Pending claims',stats.pending_claims||0,Clock3],['Approved',stats.approved_claims||0,CheckCircle2],['Rejected',stats.rejected_claims||0,XCircle]].map(([n,v,I]:any)=><div className="stat"><span>{n}</span><I/><strong>{v}</strong></div>)}</div><section className="panel"><h3>Recent claims</h3>{error&&<p className="error">{error}</p>}<Table items={items.slice(0,6)} officer={officer}/></section></>}
function Claims({
  officer,
  admin = false,
}: {
  officer: boolean;
  admin?: boolean;
}) {
  const { items, error } = useClaims();
  const [q, Q] = useState('');
  const [s, S] = useState('all');

  const rows = items.filter(c =>
    (c.reference + c.facility_name + c.patient_name)
      .toLowerCase()
      .includes(q.toLowerCase()) &&
    (s === 'all' || c.status === s)
  );

  return (
    <>
      <Title
        title={
          admin
            ? 'All insurance claims'
            : officer
            ? 'All claims'
            : 'My claims'
        }
        sub="Search and manage submitted claims."
        action={
          !officer && !admin ? (
            <Link className="primary" to="/patient/claims/new">
              New claim
            </Link>
          ) : null
        }
      />

      <section className="panel">
        <div className="filters">
          <input
            placeholder="Search claims…"
            value={q}
            onChange={e => Q(e.target.value)}
          />

          <select
            value={s}
            onChange={e => S(e.target.value)}
          >
            <option value="all">All statuses</option>

            {['submitted', 'under_review', 'approved', 'rejected'].map(x => (
              <option key={x} value={x}>{x}</option>
            ))}
          </select>
        </div>

        {error && <p className="error">{error}</p>}

        <Table
          items={rows}
          officer={officer}
          admin={admin}
        />
      </section>
    </>
  );
}function NewClaim(){const [fac,F]=useState<any[]>([]),[facility,A]=useState(''),[amount,B]=useState(''),[desc,C]=useState(''),[file,G]=useState<File|null>(null),[err,E]=useState('');const nav=useNavigate();useEffect(()=>{api.get('/facilities/').then(r=>F(r.data)).catch(()=>{})},[]);return <><Title title="Submit a new claim" sub="Enter treatment details and supporting documents."/><form className="panel form" onSubmit={async e=>{e.preventDefault();try{const {data}=await api.post('/claims/',{facility:Number(facility),amount,description:desc});if(file){const fd=new FormData();fd.append('file',file);await api.post(`/claims/${data.id}/upload_document/`,fd)}nav(`/patient/claims/${data.id}`)}catch{E('Could not submit. Check facility and required fields.')}}}><label>Healthcare facility<select required value={facility} onChange={e=>A(e.target.value)}><option value="">Select facility</option>{fac.map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label><label>Amount claimed (RWF)<input type="number" min="1" required value={amount} onChange={e=>B(e.target.value)}/></label><label>Additional information<textarea rows={4} value={desc} onChange={e=>C(e.target.value)}/></label><label className="upload"><Upload/> {file?.name||'Upload invoice or supporting document'}<input type="file" onChange={e=>G(e.target.files?.[0]||null)}/></label>{err&&<p className="error">{err}</p>}<button className="primary">Submit claim</button></form></>}
function Detail({
  officer,
  admin = false,
}: {
  officer: boolean;
  admin?: boolean;
}) {
  const { id } = useParams();

  const [c, C] = useState<C | null>(null);
  const [reason, R] = useState('');
  const [err, E] = useState('');
  const [downloading, SetDownloading] = useState<number | null>(null);

  const load = () => {
    api.get(`/claims/${id}/`)
      .then(r => C(r.data))
      .catch(() => E('Claim could not be loaded.'));
  };

  useEffect(() => {
    load();
  }, [id]);

  const review = async (decision: string) => {
    try {
      await api.post(`/claims/${id}/review/`, {
        decision,
        reason,
      });

      load();
    } catch (error: any) {
      E(
        error?.response?.data?.detail ||
        'Could not save decision. Rejection requires a reason.'
      );
    }
  };

  const downloadDocument = async (
    documentId: number,
    filename: string
  ) => {
    try {
      SetDownloading(documentId);
      E('');

      const response = await api.get(
        `/documents/${documentId}/download/`,
        {
          responseType: 'blob',
        }
      );

      const blob = new Blob([response.data]);
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement('a');
      link.href = url;
      link.download = filename;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);

    } catch (error) {
      E('Unable to download this document. Check your permissions and try again.');
    } finally {
      SetDownloading(null);
    }
  };

  if (!c) {
    return <p>{err || 'Loading claim…'}</p>;
  }

  return (
    <>
      <Title
        title={
          admin
            ? 'Administrator claim details'
            : officer
            ? 'Review claim'
            : 'Claim details and tracking'
        }
        sub={c.reference}
      />

      <div className="detail-grid">
        <section className="panel">
          <h3>Claim information</h3>

          <p>Patient: {c.patient_name}</p>
          <p>Facility: {c.facility_name}</p>

          <p>
            Amount: RWF {Number(c.amount).toLocaleString()}
          </p>

          <p>Description: {c.description || 'No additional information.'}</p>

          <Badge s={c.status} />
        </section>

        <section className="panel">
          <h3>Status timeline</h3>

          {c.history.map(h => (
            <p className="history" key={h.id}>
              <b>{h.status}</b>
              <br />
              {new Date(h.created_at).toLocaleString()}
              <br />
              {h.note}
            </p>
          ))}

          <h3>Supporting documents</h3>

          {c.documents.length === 0 ? (
            <p className="empty">
              No documents have been uploaded for this claim.
            </p>
          ) : (
            <div className="document-list">
              {c.documents.map(d => (
                <div className="doc" key={d.id}>
                  <FileText size={18} />

                  <span>{d.original_name}</span>

                  <button
                    type="button"
                    className="secondary"
                    disabled={downloading === d.id}
                    onClick={() =>
                      downloadDocument(d.id, d.original_name)
                    }
                  >
                    {downloading === d.id
                      ? 'Downloading...'
                      : 'Download'}
                  </button>
                </div>
              ))}
            </div>
          )}

          {err && <p className="error">{err}</p>}
        </section>
      </div>

      {officer && (
        <section className="panel form">
          <h3>Officer decision</h3>

          <label>
            Review note / rejection reason

            <textarea
              rows={3}
              value={reason}
              onChange={e => R(e.target.value)}
            />
          </label>

          <div className="actions">
            <button
              className="secondary"
              onClick={() => review('under_review')}
            >
              Mark under review
            </button>

            <button
              className="danger"
              onClick={() => review('rejected')}
            >
              Reject
            </button>

            <button
              className="primary"
              onClick={() => review('approved')}
            >
              Approve
            </button>
          </div>

          {err && <p className="error">{err}</p>}
        </section>
      )}
    </>
  );
}function Notifications(){const [items,I]=useState<any[]>([]);useEffect(()=>{api.get('/notifications/').then(r=>I(r.data)).catch(()=>{})},[]);return <><Title title="Notifications" sub="Claim status updates and account messages."/><section className="panel">{items.map(x=><p className="notice" key={x.id}><b>{x.title}</b><br/>{x.message}</p>)}{!items.length&&<p className="empty">No notifications yet.</p>}</section></>}
function Profile({user}:{user:U}){const [first,F]=useState(user.first_name),[last,L]=useState(user.last_name),[phone,P]=useState(user.phone),[msg,M]=useState('');return <><Title title="My profile" sub="Manage your personal and contact information."/><form className="panel form" onSubmit={async e=>{e.preventDefault();try{await api.patch('/auth/me/',{first_name:first,last_name:last,phone});M('Profile updated')}catch{M('Could not save profile')}}}><label>First name<input value={first} onChange={e=>F(e.target.value)}/></label><label>Last name<input value={last} onChange={e=>L(e.target.value)}/></label><label>Email<input disabled value={user.email}/></label><label>Phone<input value={phone} onChange={e=>P(e.target.value)}/></label><p>{msg}</p><button className="primary">Save changes</button></form></>}


function AdminDashboard() {
  const [data, setData] = useState<any>({
    pending_officers: [],
    pending_count: 0,
    total_officers: 0,
    approved_officers: 0,
    rejected_officers: 0,
  });

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState<number | null>(null);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const loadRegistrations = () => {
    setLoading(true);
    setError('');

    api.get('/admin/officer-registrations/')
      .then(response => {
        setData(response.data);
      })
      .catch(err => {
        setError(
          err?.response?.data?.detail ||
          'Could not load officer registrations.'
        );
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRegistrations();
  }, []);

  const decide = async (id: number, decision: 'approve' | 'reject') => {
    const confirmed = window.confirm(
      decision === 'approve'
        ? 'Are you sure you want to approve this officer?'
        : 'Are you sure you want to reject this registration?'
    );

    if (!confirmed) return;

    setBusy(id);
    setError('');
    setMessage('');

    try {
      const response = await api.post(
        `/admin/officer-registrations/${id}/${decision}/`
      );

      setMessage(response.data.detail);
      loadRegistrations();
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
        'The registration decision could not be saved.'
      );
    } finally {
      setBusy(null);
    }
  };

  return (
    <>
      <Title
        title="Administrator dashboard"
        sub="Manage insurance officer registrations and account approvals."
      />

        <div className="stats">
            <div className="stat">
            <span>Total officers</span>
            <UserRound />
            <strong>{data.total_officers}</strong>
            </div>

            <div className="stat">
            <span>Pending approvals</span>
            <Clock3 />
            <strong>{data.pending_count}</strong>
            </div>

            <div className="stat">
            <span>Approved officers</span>
            <CheckCircle2 />
            <strong>{data.approved_officers}</strong>
            </div>

            <div className="stat">
            <span>Rejected registrations</span>
            <XCircle />
            <strong>{data.rejected_officers}</strong>
            </div>
        </div>

        <section className="panel">
            <div className="approval-heading">
            <div>
                <h3>Pending officer registrations</h3>
                <p>Review the details before approving or rejecting an account.</p>
            </div>

            <button
                className="secondary"
                onClick={loadRegistrations}
                disabled={loading}
            >
                Refresh
            </button>
            </div>

            {message && <p className="success-message">{message}</p>}
            {error && <p className="error">{error}</p>}

            {loading ? (
            <p className="empty">Loading registrations...</p>
            ) : data.pending_officers.length === 0 ? (
            <div className="empty">
                <CheckCircle2 size={30} />
                <p>There are no pending officer registrations.</p>
            </div>
            ) : (
            <div className="approval-list">
                {data.pending_officers.map((officer: any) => (
                <article className="approval-card" key={officer.id}>
                    <div className="approval-details">
                    <div className="approval-avatar">
                        <UserRound size={22} />
                    </div>

                    <div>
                        <h4>
                        {officer.first_name} {officer.last_name}
                        </h4>
                        <p>{officer.email}</p>
                    </div>
                    </div>

                    <div className="approval-information">
                    <div>
                        <small>Phone number</small>
                        <p>{officer.phone || 'Not provided'}</p>
                    </div>

                    <div>
                        <small>Healthcare facility</small>
                        <p>{officer.facility}</p>
                    </div>

                    <div>
                        <small>District</small>
                        <p>{officer.district || 'Not provided'}</p>
                    </div>

                    <div>
                        <small>Registration date</small>
                        <p>
                        {new Date(officer.date_joined).toLocaleDateString()}
                        </p>
                    </div>
                    </div>

                    <div className="approval-footer">
                    <Badge s="pending" />

                    <div className="approval-actions">
                        <button
                        className="danger"
                        disabled={busy === officer.id}
                        onClick={() => decide(officer.id, 'reject')}
                        >
                        {busy === officer.id ? 'Processing...' : 'Reject'}
                        </button>

                        <button
                        className="primary"
                        disabled={busy === officer.id}
                        onClick={() => decide(officer.id, 'approve')}
                        >
                        {busy === officer.id ? 'Processing...' : 'Approve'}
                        </button>
                    </div>
                    </div>
                </article>
                ))}
            </div>
            )}
        </section>
    </>
  );
}
