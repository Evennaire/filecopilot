import React, { Component, CSSProperties } from 'react';
import { isDescendant } from '@/lib/react-sortable-tree/utils/tree-data-utils.js';
import classnames from '@/lib/react-sortable-tree/utils/classnames.js';
import '@/lib/react-sortable-tree/node-renderer-default.css';

interface CustomNodeRendererProps {
  scaffoldBlockPxWidth: number;
  toggleChildrenVisibility?: (params: { node: any; path: any; treeIndex: number }) => void;
  connectDragPreview: (element: JSX.Element, options?: any) => JSX.Element;
  connectDragSource: (element: JSX.Element, options?: any) => JSX.Element;
  isDragging: boolean;
  canDrop: boolean;
  canDrag: boolean;
  node: any;
  title?: string | JSX.Element | ((data: any) => JSX.Element);
  subtitle?: string | JSX.Element | ((data: any) => JSX.Element);
  draggedNode?: any;
  path: Array<string | number>;
  treeIndex: number;
  isSearchMatch?: boolean;
  isSearchFocus?: boolean;
  buttons?: JSX.Element[];
  className?: string;
  style?: React.CSSProperties;
  didDrop?: boolean;
  treeId: string;
  isOver: boolean;
  parentNode?: any;
  rowDirection?: 'ltr' | 'rtl';
}

class CustomNodeRenderer extends Component<CustomNodeRendererProps> {
  static defaultProps = {
    isSearchMatch: false,
    isSearchFocus: false,
    canDrag: false,
    toggleChildrenVisibility: null,
    buttons: [],
    className: '',
    style: {},
    parentNode: null,
    draggedNode: null,
    canDrop: false,
    title: null,
    subtitle: null,
    rowDirection: 'ltr',
  };

  render() {
    const {
      scaffoldBlockPxWidth,
      toggleChildrenVisibility,
      connectDragPreview,
      connectDragSource,
      isDragging,
      canDrop,
      canDrag,
      node,
      title,
      subtitle,
      draggedNode,
      path,
      treeIndex,
      isSearchMatch,
      isSearchFocus,
      buttons,
      className,
      style,
      didDrop,
      rowDirection,
      ...otherProps
    } = this.props;
    const nodeTitle = title || node.title;
    const nodeSubtitle = subtitle || node.subtitle;
    const rowDirectionClass = rowDirection === 'rtl' ? 'rst__rtl' : null;

    let handle;
    if (canDrag) {
      if (typeof node.children === 'function' && node.expanded) {
        handle = (
          <div className="rst__loadingHandle">
            <div className="rst__loadingCircle">
              {[...new Array(12)].map((_, index) => (
                <div key={index} className={classnames('rst__loadingCirclePoint', rowDirectionClass)} />
              ))}
            </div>
          </div>
        );
      } else {
        handle = connectDragSource(<div className="rst__moveHandle" />, { dropEffect: 'copy' });
      }
    }

    const isDraggedDescendant = draggedNode && isDescendant(draggedNode, node);
    const isLandingPadActive = !didDrop && isDragging;

    let buttonStyle: CSSProperties = { left: -0.5 * scaffoldBlockPxWidth };
    if (rowDirection === 'rtl') {
      buttonStyle = { right: -0.5 * scaffoldBlockPxWidth };
    }

    return (
      <div style={{ height: '100%' }} {...otherProps}>
        {toggleChildrenVisibility && node.children && (node.children.length > 0 || typeof node.children === 'function') && (
          <div>
            <button
              type="button"
              aria-label={node.expanded ? 'Collapse' : 'Expand'}
              className={classnames(node.expanded ? 'rst__collapseButton' : 'rst__expandButton', rowDirectionClass)}
              style={buttonStyle}
              onClick={() => toggleChildrenVisibility({ node, path, treeIndex })}
            />
            {node.expanded && !isDragging && (
              <div style={{ width: scaffoldBlockPxWidth }} className={classnames('rst__lineChildren', rowDirectionClass)} />
            )}
          </div>
        )}
        <div className={classnames('rst__rowWrapper', rowDirectionClass)}>
          {connectDragPreview(
            <div
              className={classnames(
                'rst__row',
                isLandingPadActive && 'rst__rowLandingPad',
                isLandingPadActive && !canDrop && 'rst__rowCancelPad',
                isSearchMatch && 'rst__rowSearchMatch',
                isSearchFocus && 'rst__rowSearchFocus',
                rowDirectionClass,
                className
              )}
              style={{ opacity: isDraggedDescendant ? 0.5 : 1, ...style }}
            >
              {handle}
              <div className={classnames('rst__rowContents', !canDrag && 'rst__rowContentsDragDisabled', rowDirectionClass)}>
                <div className={classnames('rst__rowLabel', rowDirectionClass)}>
                  <span className={classnames('rst__rowTitle', node.subtitle && 'rst__rowTitleWithSubtitle')}>
                    {typeof nodeTitle === 'function' ? nodeTitle({ node, path, treeIndex }) : nodeTitle}
                  </span>
                  {nodeSubtitle && (
                    <span className="rst__rowSubtitle">
                      {typeof nodeSubtitle === 'function' ? nodeSubtitle({ node, path, treeIndex }) : nodeSubtitle}
                    </span>
                  )}
                </div>
                <div className="rst__rowToolbar">
                  {buttons?.map((btn, index) => (
                    <div key={index} className="rst__toolbarButton">
                      {btn}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }
}

export default CustomNodeRenderer;