import React, { useState, useEffect, ReactNode } from 'react';
import { Button } from '@/components/ui/button';
import { ChevronDownIcon, ChevronUpIcon } from '@radix-ui/react-icons';



interface CollapsibleCardProps {
  children: ReactNode;
  title: string;

  isCollapsed: boolean;
  toggleCollapse: () => void;
  defaultCollapsed?: boolean;
  onToggle?: (isCollapsedAfterToggle: boolean) => void;
  handleCollapsed: (target: string, collapsed: boolean, level: any) => void;
}


const CollapsibleCard: React.FC<CollapsibleCardProps> = ({ children, title, isCollapsed, toggleCollapse, handleCollapsed, defaultCollapsed=true, onToggle=null }) => {
  // const [isCollapsed, setIsCollapsed] = useState(defaultCollapsed);
  // useEffect(() => {
  //   setIsCollapsed(defaultCollapsed);
  // }, [defaultCollapsed]);

  // function toggleCollapse() {
  //   onToggle && onToggle(!isCollapsed);
  //   setIsCollapsed(!isCollapsed);
  //   handleCollapsed(title, isCollapsed, isCollapsed? 2:1);
  // } 

  return (
    <div className="gap-1" style={{ marginBottom: '-20px' }}>
      {/* <div className="flex items-center ml-2 mt-2 p-2" onClick={toggleCollapse} style={{ cursor: 'pointer' }}>
        {isCollapsed ? <ChevronDownIcon className="w-4 h-4" /> : <ChevronUpIcon className="w-4 h-4" />}
        <p>{title}</p>
      </div> */}
      {!isCollapsed && (
        <div>
          {children}
        </div>
      )}
    </div>
  );
};

export default CollapsibleCard;
