// This file is part of InvenioRDM (rp3 instance).
//
// Deposit widget for the `cti:project` custom field.

import { showHideOverridableWithDynamicId } from "react-invenio-forms";

import { CtiNestedComponent } from "./CtiNested";

// Named subclass so the wrapped component keeps a widget-specific name
// (same export pattern as upstream Journal.js). All rendering is driven
// by the props declared for `cti:project` in invenio.cfg.
class CtiProjectComponent extends CtiNestedComponent {}

export const CtiProject = showHideOverridableWithDynamicId(CtiProjectComponent);
