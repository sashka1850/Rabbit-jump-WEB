using UnityEngine;

[DefaultExecutionOrder(100)]
public class Scrolling : MonoBehaviour
{
    [Min(0.01f)] public float backgroundSize = 19f;
    [Range(0f, 1f)] public float paralaxSpeed;
    [SerializeField] private Transform trackingTarget;

    private Camera viewCamera;
    private Transform cameraRig;
    private Rigidbody2D trackingBody;
    private Transform[] sections;
    private Vector3[] initialPositions;
    private Vector3 initialLayerPosition;
    private float initialCameraX;

    private void Start()
    {
        viewCamera = Camera.main;
        if (viewCamera == null || transform.childCount == 0 || backgroundSize <= 0f)
        {
            Debug.LogError("Scrolling requires a main camera, sections and a positive section width.", this);
            enabled = false;
            return;
        }

        CameraFollow follow = viewCamera.GetComponentInParent<CameraFollow>();
        cameraRig = follow != null ? follow.transform : viewCamera.transform;
        if (trackingTarget != null)
        {
            trackingBody = trackingTarget.GetComponent<Rigidbody2D>();
        }
        initialCameraX = cameraRig.position.x;
        initialLayerPosition = transform.position;

        sections = new Transform[transform.childCount];
        initialPositions = new Vector3[sections.Length];
        for (int i = 0; i < sections.Length; i++)
        {
            sections[i] = transform.GetChild(i);
            initialPositions[i] = sections[i].localPosition;
        }
    }

    private void LateUpdate()
    {
        if (trackingTarget != null)
        {
            return;
        }

        float cameraX = cameraRig.position.x;
        float cameraHalfWidth = viewCamera.orthographicSize * viewCamera.aspect;
        transform.position = initialLayerPosition + Vector3.right * ((cameraX - initialCameraX) * paralaxSpeed);
        PositionSections(cameraX - cameraHalfWidth);
    }

    private void FixedUpdate()
    {
        if (trackingTarget != null)
        {
            float targetX = trackingBody != null ? trackingBody.position.x : trackingTarget.position.x;
            PositionSections(targetX - backgroundSize * 0.5f);
        }
    }

    private void PositionSections(float leftEdge)
    {
        float cycleWidth = backgroundSize * sections.Length;
        for (int i = 0; i < sections.Length; i++)
        {
            Vector3 initial = initialPositions[i];
            float rightEdge = transform.TransformPoint(initial).x + backgroundSize * 0.5f;
            int cycles = Mathf.CeilToInt((leftEdge - rightEdge) / cycleWidth);
            initial.x += cycles * cycleWidth;
            if (sections[i].localPosition != initial)
            {
                sections[i].localPosition = initial;
            }
        }
    }
}
