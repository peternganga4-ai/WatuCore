import { useState } from 'react';
import PageHeader from '../../components/layout/PageHeader';
import Tabs from '../../components/common/Tabs';
import ErrorState from '../../components/common/ErrorState';
import { Loader } from '../../components/common/Spinner';
import { useUI } from '../../context/UIContext';
import { useEmployeeDirectory } from './useEmployeeDirectory';
import EmployeeDocumentsTab from './components/EmployeeDocumentsTab';
import DocumentRequestsTab from './components/DocumentRequestsTab';
import ChangeRequestsTab from './components/ChangeRequestsTab';
import CategoriesTab from './components/CategoriesTab';

const TABS = [
  { value: 'documents', label: 'Employee documents' },
  { value: 'requests', label: 'Document requests' },
  { value: 'changes', label: 'Profile changes' },
  { value: 'categories', label: 'Categories' },
];

/**
 * HR desk for documents and profile change requests (HR managers and company
 * admins). Every action is authorised again by the API.
 */
export default function EmployeeRequestsPage() {
  const { toast } = useUI();
  const [tab, setTab] = useState('documents');
  const directory = useEmployeeDirectory();
  if (directory.loading) return <Loader label="Loading employee requests…" />;
  if (directory.error) {
    return <ErrorState description={directory.error} onRetry={directory.reload} />;
  }
  const shared = { directory: directory.data, reloadDirectory: directory.reload, toast };
  return (
    <div>
      <PageHeader title="Employee requests"
        description="Review documents, request missing ones and decide profile changes." />
      <section className="card overflow-hidden">
        <div className="border-b border-[#F0EDF8] px-4 pt-4">
          <Tabs active={tab} onChange={setTab} tabs={TABS} />
        </div>
        <div className="p-4">
          {tab === 'documents' && <EmployeeDocumentsTab {...shared} />}
          {tab === 'requests' && <DocumentRequestsTab {...shared} />}
          {tab === 'changes' && <ChangeRequestsTab {...shared} />}
          {tab === 'categories' && <CategoriesTab {...shared} />}
        </div>
      </section>
    </div>
  );
}
