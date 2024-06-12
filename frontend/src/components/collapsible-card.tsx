import React, { useState, useEffect, ReactNode } from 'react';
import { Button } from '@/components/ui/button';
import { ChevronDownIcon, ChevronUpIcon } from '@radix-ui/react-icons';

interface CollapsibleCardProps {
  children: ReactNode;
  title: string;
  defaultCollapsed?: boolean;
  onToggle?: (isCollapsedAfterToggle: boolean) => void;
}

const CollapsibleCard: React.FC<CollapsibleCardProps> = ({ children, title, defaultCollapsed=true, onToggle=null }) => {
  const [isCollapsed, setIsCollapsed] = useState(defaultCollapsed);
  useEffect(() => {
    setIsCollapsed(defaultCollapsed);
  }, [defaultCollapsed]);

  const toggleCollapse = () => {
    onToggle && onToggle(!isCollapsed);
    setIsCollapsed(!isCollapsed);
  };

  return (
    <div className="gap-1" style={{marginBottom:'-20px'}}>
      <Button variant="ghost" size="sm" onClick={toggleCollapse} className="flex items-center ml-2 mt-2 p-2" style={{ flexDirection: "row", alignItems: "center" }}>
        {isCollapsed ? <ChevronDownIcon className="w-4 h-4" /> : <ChevronUpIcon className="w-4 h-4" />}
        {/* <p>历史记录</p> */}
        <p>{title}</p>
      </Button>
      {!isCollapsed && (
        // <div style={{ padding: '10px' }}>
        <div>
          {children}
        </div>
      )}
    </div>
  );
};

export default CollapsibleCard;